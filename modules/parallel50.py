"""50x parallel capacity: concurrency, not magic CPU.

Premise attacked: "50x parallel" cannot mean 50x CPU speed on a
4-core box. It can mean, measurably:
  - 50x in-flight capacity (1 serial -> 50 concurrent) for
    I/O / API / judge / ingestion work, which is most agent work
  - ~cores-x for CPU-bound work via process pool (measured, capped)
  - dedupe/cache hits remove work entirely (measured hit rate)
  - batching amortizes per-call overhead
Claim rule: speedup only from measured elapsed/throughput.
Budget rule: hard cap ledger; routing refuses paid work past cap.
Empty-spin guard: a cycle with no evidence delta twice stops.
"""
import asyncio, hashlib, json, math, time
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor


def _finite(x, name, lo=0.0, strict=False):
    """Measured/budget numbers: finite, non-bool, bounded. NaN
    comparisons are all False, so an unguarded NaN cap or charge
    disables the budget gate silently (docs/129)."""
    if isinstance(x, bool) or not isinstance(x, (int, float)) \
            or not math.isfinite(x) or x < lo or (strict and x == lo):
        raise ValueError(f"{name} must be finite and "
                         f"{'>' if strict else '>='} {lo}, got {x!r}")
    return float(x)


def _pos_int(x, name, lo=1):
    if isinstance(x, bool) or not isinstance(x, int) or x < lo:
        raise ValueError(f"{name} must be an int >= {lo}, got {x!r}")
    return x


def _flag(x, name):
    """One flag definition: True/1 on, False/0/None off, strings
    never (needs_api="no" charged the paid route, docs/129)."""
    if x is True or (type(x) is int and x == 1):
        return True
    if x is None or x is False or (type(x) is int and x == 0):
        return False
    raise ValueError(f"{name} must be True/1 or False/0/None, got {x!r}")


class BudgetExceeded(Exception):
    pass


class BudgetLedger:
    """Hard cap. Mechanism budget only; default $10, spent tracked."""
    def __init__(self, cap_usd=10.0):
        self.cap = _finite(cap_usd, "cap_usd")
        self.spent, self.entries = 0.0, []

    def charge(self, route, est_usd):
        if not isinstance(route, str) or not route.strip():
            raise ValueError(f"route must be non-blank, got {route!r}")
        est_usd = _finite(est_usd, "est_usd")
        if self.spent + est_usd > self.cap:
            raise BudgetExceeded(
                f"cap ${self.cap:.2f} would be exceeded "
                f"(spent ${self.spent:.4f} + ${est_usd:.4f})")
        self.spent += est_usd
        self.entries.append({"route": route, "usd": est_usd})

    def report(self):
        return {"cap_usd": self.cap, "spent_usd": round(self.spent, 4),
                "remaining_usd": round(self.cap - self.spent, 4),
                "charges": len(self.entries)}


# route: (kind, est_usd_per_task) local/free first, paid last
ROUTES = {"local": 0.0, "free": 0.0, "api": 0.002}


def route_task(task, ledger, allow_paid=True):
    """Cheapest sufficient route; paid only if task needs it."""
    if _flag(task.get("needs_api"), "needs_api") \
            and _flag(allow_paid, "allow_paid"):
        ledger.charge("api", task.get("est_usd", ROUTES["api"]))
        return "api"
    return "free" if _flag(task.get("needs_judge"),
                           "needs_judge") else "local"


class DedupeCache:
    def __init__(self, max_entries=100000):
        self._s, self.hits, self.misses = {}, 0, 0
        self.max_entries = _pos_int(max_entries, "max_entries")

    @staticmethod
    def key(payload):
        # allow_nan=False: NaN/inf payloads raise instead of
        # deduping against each other on a non-JSON token.
        return hashlib.sha256(json.dumps(
            payload, sort_keys=True, ensure_ascii=False,
            allow_nan=False).encode()).hexdigest()

    _MISS = object()

    def get(self, payload):
        # Sentinel, not None: a cached None result is a hit, not
        # a miss that re-runs the work (docs/129).
        v = self._s.get(self.key(payload), self._MISS)
        hit = v is not self._MISS
        self.hits, self.misses = (self.hits + hit,
                                  self.misses + (not hit))
        return v if hit else None

    def __contains__(self, payload):
        return self.key(payload) in self._s

    def put(self, payload, value):
        if len(self._s) >= self.max_entries:
            self._s.pop(next(iter(self._s)))  # FIFO eviction
        self._s[self.key(payload)] = value

    def stats(self):
        n = self.hits + self.misses
        return {"hits": self.hits, "misses": self.misses,
                "hit_rate": round(self.hits / n, 4) if n else None,
                "entries": len(self._s)}


def batch(items, size=50):
    # size=-1 silently returned [] and dropped every item.
    size = _pos_int(size, "size")
    if not isinstance(items, (list, tuple)):
        raise ValueError(f"items must be a list/tuple, got {items!r}")
    items = list(items)
    return [items[i:i + size] for i in range(0, len(items), size)]


class ParallelScheduler:
    """Async priority scheduler: bounded queue = backpressure.

    max_inflight is the capacity knob (default 50 = 50x serial).
    Queue full -> submit returns 'deferred', never unbounded memory.
    """
    def __init__(self, max_inflight=50, queue_max=500,
                 timeout_s=30.0, retries=1, ledger=None):
        # max_inflight=0 deadlocked on a zero semaphore;
        # queue_max=-1 sliced tasks into the wrong bucket.
        self.max_inflight = _pos_int(max_inflight, "max_inflight")
        self.queue_max = _pos_int(queue_max, "queue_max")
        self.timeout_s = _finite(timeout_s, "timeout_s", strict=True)
        self.retries = _pos_int(retries, "retries", lo=0)
        self.sem = asyncio.Semaphore(self.max_inflight)
        self.ledger = ledger or BudgetLedger()
        self.cache = DedupeCache()
        self.inflight = self.peak_inflight = 0
        self.done = self.failed = self.deferred = self.deduped = 0
        self.latencies = []
        self._pending = {}  # key -> Future, in-flight dedupe

    async def _run_one(self, task, fn):
        if task["payload"] in self.cache:
            self.deduped += 1
            return {"id": task["id"],
                    "result": self.cache.get(task["payload"]),
                    "deduped": True}
        key = DedupeCache.key(task["payload"])
        if key in self._pending:  # identical work already in flight
            self.deduped += 1
            out = await self._pending[key]
            # Share the whole outcome: a failed original must not
            # read as a deduped success with result None.
            return {**out, "id": task["id"], "deduped": True}
        fut = asyncio.get_event_loop().create_future()
        self._pending[key] = fut
        try:
            out = await self._execute(task, fn)
        except asyncio.CancelledError as e:
            if not fut.done():  # never leave waiters hanging
                fut.set_exception(e)
            self._pending.pop(key, None)
            raise
        except Exception as e:  # per-task data, shared with waiters
            self.failed += 1
            out = {"id": task["id"], "error": type(e).__name__}
        if not fut.done():
            fut.set_result(out)
        self._pending.pop(key, None)
        return out

    async def _execute(self, task, fn):
        try:
            route = route_task(task, self.ledger)
        except Exception as e:
            # BudgetExceeded is per-task data, not a run crash
            # that orphans in-flight dedupe waiters.
            self.failed += 1
            return {"id": task["id"], "error": type(e).__name__}
        async with self.sem:
            self.inflight += 1
            self.peak_inflight = max(self.peak_inflight, self.inflight)
            t0 = time.perf_counter()
            try:
                for attempt in range(self.retries + 1):
                    try:
                        r = await asyncio.wait_for(
                            fn(task, route), self.timeout_s)
                        break
                    except Exception:
                        if attempt == self.retries:
                            raise
                        await asyncio.sleep(0.01 * (2 ** attempt))
                self.cache.put(task["payload"], r)
                self.done += 1
                return {"id": task["id"], "result": r, "route": route}
            except Exception as e:  # failure is data, not crash
                self.failed += 1
                return {"id": task["id"], "error": type(e).__name__}
            finally:
                self.latencies.append(time.perf_counter() - t0)
                self.inflight -= 1

    async def run(self, tasks, fn):
        """Priority order; overflow deferred (backpressure)."""
        if not isinstance(tasks, (list, tuple)):
            raise ValueError(f"tasks must be a list, got {tasks!r}")
        seen = set()
        for t in tasks:
            if not isinstance(t, dict) or "id" not in t \
                    or "payload" not in t:
                raise ValueError(f"task needs id and payload: {t!r}")
            ident = (type(t["id"]).__name__, t["id"])
            try:
                hash(ident)
            except TypeError:
                raise ValueError(f"task id must be hashable: {t!r}")
            if ident in seen:
                raise ValueError(f"duplicate task id: {t['id']!r}")
            seen.add(ident)
            _finite(t.get("priority", 0), "priority", lo=-math.inf)
            DedupeCache.key(t["payload"])  # JSON shape, no NaN token
        ordered = sorted(tasks, key=lambda t: -t.get("priority", 0))
        accepted, overflow = ordered[:self.queue_max], ordered[self.queue_max:]
        self.deferred += len(overflow)
        t0 = time.perf_counter()
        results = await asyncio.gather(
            *[self._run_one(t, fn) for t in accepted])
        elapsed = time.perf_counter() - t0
        return {"results": results,
                "deferred_ids": [t["id"] for t in overflow],
                "metrics": self.metrics(elapsed, len(accepted))}

    def metrics(self, elapsed, n):
        elapsed = _finite(elapsed, "elapsed")
        n = _pos_int(n, "n", lo=0)
        lat = sorted(self.latencies)
        def pct(p):
            return round(lat[min(len(lat) - 1, int(p * len(lat)))], 4) \
                if lat else None
        return {"tasks": n, "elapsed_s": round(elapsed, 4),
                "throughput_per_s": round(n / elapsed, 2) if elapsed else None,
                "peak_inflight": self.peak_inflight,
                "capacity_x_vs_serial": self.peak_inflight,
                "done": self.done, "failed": self.failed,
                "deferred": self.deferred, "deduped": self.deduped,
                "p50_s": pct(0.5), "p95_s": pct(0.95),
                "cache": self.cache.stats(),
                "budget": self.ledger.report()}


def cpu_pool_map(fn, items, workers=None):
    """CPU-bound: process pool, honest cores cap. fn must pickle."""
    import os
    w = _pos_int(workers, "workers") if workers is not None \
        else (os.cpu_count() or 1)
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=w) as ex:
        out = list(ex.map(fn, items))
    return {"results": out, "workers": w,
            "elapsed_s": round(time.perf_counter() - t0, 4)}


def thread_pool_map(fn, items, workers=50):
    """Blocking I/O: thread pool, 50 concurrent by default."""
    workers = _pos_int(workers, "workers")
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        out = list(ex.map(fn, items))
    return {"results": out, "workers": workers,
            "elapsed_s": round(time.perf_counter() - t0, 4)}


class EmptySpinGuard:
    """Two cycles with no evidence delta -> stop, do not spin."""
    def __init__(self, max_stagnant=2):
        self.stagnant = 0
        self.max_stagnant = _pos_int(max_stagnant, "max_stagnant")

    def observe(self, evidence_delta):
        evidence_delta = _finite(evidence_delta, "evidence_delta",
                                 lo=-math.inf)
        self.stagnant = 0 if evidence_delta > 0 else self.stagnant + 1
        return {"continue": self.stagnant < self.max_stagnant,
                "stagnant_cycles": self.stagnant}


def capacity_plan(serial_inflight=1, target_x=50, cores=4):
    serial_inflight = _pos_int(serial_inflight, "serial_inflight")
    target_x = _finite(target_x, "target_x", strict=True)
    if target_x == int(target_x):
        target_x = int(target_x)
    cores = _pos_int(cores, "cores")
    return {"target_inflight": serial_inflight * target_x,
            "io_capacity_x": target_x,
            "cpu_capacity_x_cap": cores,
            "claim": None,
            "note": "50x = in-flight concurrency for I/O/API/judge "
                    "work; CPU speedup capped near cores; both "
                    "claimed only from measured throughput"}
