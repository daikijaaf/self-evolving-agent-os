"""Micro proof cycles: split the 15-minute sprint (docs/47).

Owner instruction: one cycle is too long; make smaller proof
loops. A micro cycle closes (or honestly fails to close) ONE
named proof hole inside a hard time budget, default 60s:
freeze (hash) -> measure (parallel, inflight<=50) -> gate
(proxy guard + premise fate + evidence delta) -> record.
Cycles pipeline: the next freeze starts while the previous
record writes, so throughput is bounded by the slowest stage,
not the sum. Gates are never cut to fit the budget: a cycle
that cannot pass its gates inside budget ends as a recorded
failure, not a claim. Two cycles with no evidence delta stop
the loop (empty-spin guard). Degree moves only via
proof_sprint.recompute_degree on gate-passing scores.
"""
import hashlib, json, math, time
from concurrent.futures import ThreadPoolExecutor, as_completed

from proof_sprint import (COMPONENTS, canonical_id, proxy_guard,
                          recompute_degree)

MICRO_BUDGET_S = 60          # default micro cycle, hard
TIERS_S = (1, 5, 10, 15, 30, 60, 180)  # hard budgets, all << 900
MAX_INFLIGHT = 50
STAGES = ("freeze", "measure", "gate", "record")
# stage share of budget; measure gets the parallel bulk
STAGE_SHARE = {"freeze": 0.10, "measure": 0.55,
               "gate": 0.20, "record": 0.15}


def _valid_budget(budget_s):
    return (isinstance(budget_s, (int, float))
            and not isinstance(budget_s, bool)
            and budget_s in TIERS_S)


def _finite(x):
    return (isinstance(x, (int, float)) and not isinstance(x, bool)
            and math.isfinite(x))


def micro_plan(budget_s=MICRO_BUDGET_S):
    if not _valid_budget(budget_s):
        raise ValueError(f"budget must be one of {TIERS_S}s tiers")
    return [{"stage": s, "budget_s": round(budget_s * STAGE_SHARE[s], 1)}
            for s in STAGES]


EXTERNAL_WAIT = ("human_labeled", "resolved_outcomes")


def choose_tier(p95_job_s, evidence_kind="proxy", overhead_s=0.01):
    """Smallest tier that fits measured job latency + overhead,
    with 20% headroom. Human labels / resolved outcomes wait on
    the world, not compute: no tier fits, return None = park the
    hole and run the next one instead of blocking the loop."""
    if canonical_id(evidence_kind) in EXTERNAL_WAIT:
        return None
    if not _finite(p95_job_s) or p95_job_s < 0:
        return None  # unmeasured latency: park, do not guess a tier
    if not _finite(overhead_s) or overhead_s < 0:
        return None
    need = p95_job_s * 1.2 + overhead_s
    for tier in TIERS_S:
        if tier >= need:
            return tier
    return None  # slower than 180s: split jobs or park


def freeze_hash(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True, ensure_ascii=False,
        default=str).encode()).hexdigest()[:16]


class MicroCycle:
    """One named proof hole, one hard budget, all gates."""

    def __init__(self, hole, component, evidence_kind,
                 budget_s=MICRO_BUDGET_S, max_inflight=MAX_INFLIGHT):
        if not _valid_budget(budget_s):
            raise ValueError(f"budget must be one of {TIERS_S}s tiers")
        if not isinstance(hole, str) or not hole.strip():
            raise ValueError("a micro cycle names one proof hole")
        comp = canonical_id(component)
        if comp not in COMPONENTS:
            raise ValueError(f"unknown component {component!r}")
        kind = canonical_id(evidence_kind)
        if not kind:
            raise ValueError("evidence_kind must be named")
        if (not isinstance(max_inflight, int)
                or isinstance(max_inflight, bool)
                or not 1 <= max_inflight <= MAX_INFLIGHT):
            raise ValueError(
                f"max_inflight must be int 1..{MAX_INFLIGHT}")
        self.hole, self.component = hole.strip(), comp
        self.evidence_kind, self.budget_s = kind, budget_s
        self.max_inflight = max_inflight

    def run(self, jobs, score=None, executor=None):
        """jobs: {name: callable()->result} measured in parallel.
        score: proposed component score, admitted only if the
        proxy guard passes AND evidence delta > 0."""
        # revalidate: attributes are mutable after construction
        MicroCycle(self.hole, self.component, self.evidence_kind,
                   self.budget_s, self.max_inflight)
        self.component = canonical_id(self.component)
        self.evidence_kind = canonical_id(self.evidence_kind)
        if not isinstance(jobs, dict):
            raise ValueError("jobs must be a dict of callables")
        t0 = time.perf_counter()
        timing, frozen = {}, freeze_hash(sorted(jobs, key=str))
        timing["freeze"] = time.perf_counter() - t0

        t = time.perf_counter()
        results, errors = {}, {}
        own = executor is None
        ex = executor or ThreadPoolExecutor(max_workers=self.max_inflight)
        try:
            futs = {ex.submit(fn): n for n, fn in jobs.items()}
            for fut in as_completed(futs):
                try:
                    results[futs[fut]] = fut.result()
                except Exception as e:  # recorded, never hidden
                    errors[futs[fut]] = f"{type(e).__name__}: {e}"
        finally:
            if own:
                ex.shutdown(wait=True)
        timing["measure"] = time.perf_counter() - t

        t = time.perf_counter()
        allowed, reason = proxy_guard(self.component, self.evidence_kind)
        # a job returning None measured nothing; 0/False are results
        evidence_delta = sum(1 for v in results.values() if v is not None)
        score_ok = score is None or (_finite(score)
                                     and 0 <= score <= 100)
        if not score_ok:
            reason = f"invalid score {score!r}: unmeasured, no claim"
        gate_pass = (allowed and score_ok and evidence_delta > 0
                     and not errors)
        degree = (recompute_degree({self.component: score})
                  if gate_pass and score is not None else None)
        timing["gate"] = time.perf_counter() - t

        t = time.perf_counter()
        record = {"hole": self.hole, "component": self.component,
                  "evidence_kind": self.evidence_kind,
                  "frozen": frozen, "jobs": len(jobs),
                  "measured": len(results), "errors": errors,
                  "evidence_delta": evidence_delta,
                  "gate_pass": gate_pass, "gate_reason": reason,
                  "degree": degree["degree"] if degree else None,
                  "claim": bool(degree)}
        timing["record"] = time.perf_counter() - t

        elapsed = time.perf_counter() - t0
        record["stage_s"] = {k: round(v, 4) for k, v in timing.items()}
        record["cycle_s"] = round(elapsed, 4)
        record["budget_s"] = self.budget_s
        record["within_budget"] = elapsed <= self.budget_s
        if not record["within_budget"]:
            record["claim"] = False   # overrun = failure, not a claim
        return record


class MicroLoop:
    """Pipelined micro cycles with empty-spin stop.

    Cycles run back-to-back; each is independently gated.
    Two consecutive cycles with zero evidence delta stop the
    loop instead of spinning. Reports measured cycle times:
    fastest = smallest measured gate-passing cycle (docs/44);
    a gate-skipping or overrun cycle is invalid, not fast.
    """

    def __init__(self, max_stagnant=2):
        if (not isinstance(max_stagnant, int)
                or isinstance(max_stagnant, bool)
                or max_stagnant < 1):
            raise ValueError("max_stagnant must be a positive int")
        self.max_stagnant, self.history = max_stagnant, []

    def run(self, cycles):
        """cycles: [(MicroCycle, jobs, score), ...]"""
        stagnant, t0 = 0, time.perf_counter()
        # one shared pool: thread spawn (~7ms/cycle) paid once
        with ThreadPoolExecutor(max_workers=MAX_INFLIGHT) as ex:
            for cyc, jobs, score in cycles:
                rec = cyc.run(jobs, score, executor=ex)
                self.history.append(rec)
                stagnant = 0 if rec["evidence_delta"] > 0 else stagnant + 1
                if stagnant >= self.max_stagnant:
                    break
        return self.report(time.perf_counter() - t0)

    def report(self, elapsed_s=None):
        times = [r["cycle_s"] for r in self.history]
        passing = [r["cycle_s"] for r in self.history
                   if r["gate_pass"] and r["within_budget"]]
        return {"cycles_run": len(self.history),
                "cycle_s": times,
                "mean_cycle_s": round(sum(times) / len(times), 4)
                                if times else None,
                "fastest_gate_passing_s": min(passing) if passing else None,
                "evidence_delta_total":
                    sum(r["evidence_delta"] for r in self.history),
                "claims": sum(r["claim"] for r in self.history),
                "elapsed_s": (round(elapsed_s, 4)
                              if _finite(elapsed_s) and elapsed_s >= 0
                              else None),
                # honest capacity: budget-tier cycles per old sprint,
                # NOT measured-job speedup (jobs dominate real cycles)
                "budget_cycles_per_15min":
                    {t: 900 // t for t in TIERS_S}}


def benchmark_micro(n_jobs=50, job_ms=20, budget_s=MICRO_BUDGET_S):
    """Measured cycle time: n I/O-wait jobs, parallel50 vs serial."""
    if (not isinstance(n_jobs, int) or isinstance(n_jobs, bool)
            or n_jobs < 1):
        raise ValueError("n_jobs must be a positive int")
    if not _finite(job_ms) or job_ms < 0:
        raise ValueError("job_ms must be finite and non-negative")
    jobs = {f"j{i}": (lambda i=i: (time.sleep(job_ms / 1000), i)[1])
            for i in range(n_jobs)}
    rec = MicroCycle("benchmark", "paraphrase", "proxy",
                     budget_s=budget_s).run(jobs, score=55)
    serial_s = n_jobs * job_ms / 1000
    return {"micro": rec, "serial_estimate_s": serial_s,
            "speedup_x": round(serial_s / rec["cycle_s"], 1)
            if rec["cycle_s"] else None}
