"""Vessel friction measurement: real operation, not size.

Measures cold import, benchmark cycle, parallel throughput under
simulated provider rate limits, shortest gated cycle, cost/outcome.
Simulated provider limits are labeled simulation; real provider
limits remain unmeasured until a live run records them.

Integrity (docs/130): a failed measurement must never raise the
score. NaN/inf/bool/string shapes raise instead of scoring:
min(100, NaN) kept 100, so speedup NaN/inf scored 88, above the
normal measured 86. _wave shapes are positive ints, latency finite
>= 0 (negative latency inflated throughput), rate_limit a positive
int or None (NaN silently disabled the simulated limit while the
result still claimed simulation).

Integrity (docs/171): vessel_score requires benchmark_cycle.rc
present, exact non-bool int, == 0. A fast-failing benchmark
(rc=1, elapsed 0.01) and an rc-less dict both scored the normal
86; rc=False would pass isinstance/==0 checks. Missing rc is
provenance-unknown, not success. Finite speedup >= 50 saturates
the throughput component by design (asserted-value provenance,
like asserted cost 0, stays a recorded residual).
"""
import asyncio, math, subprocess, sys, time

def _finite(v, name, lo=None):
    if isinstance(v, bool) or not isinstance(v, (int, float)) \
            or not math.isfinite(v):
        raise ValueError(f"{name} must be a finite number, got {v!r}")
    if lo is not None and v < lo:
        raise ValueError(f"{name} must be >= {lo}, got {v!r}")
    return v

def _pos_int(v, name):
    if isinstance(v, bool) or not isinstance(v, int) or v < 1:
        raise ValueError(f"{name} must be a positive int, got {v!r}")
    return v

def timed(cmd, cwd="."):
    if not isinstance(cmd, str) or not cmd.strip():
        raise ValueError(f"cmd must be a non-blank string, got {cmd!r}")
    if not isinstance(cwd, str) or not cwd.strip():
        raise ValueError(f"cwd must be a non-blank string, got {cwd!r}")
    t=time.perf_counter(); r=subprocess.run(cmd,shell=True,cwd=cwd,capture_output=True,text=True)
    return {"elapsed_s":round(time.perf_counter()-t,4),"rc":r.returncode}

async def _wave(inflight, n=100, latency=0.02, rate_limit=None):
    _pos_int(inflight, "inflight"); _pos_int(n, "n")
    _finite(latency, "latency", lo=0)
    if rate_limit is not None:
        _pos_int(rate_limit, "rate_limit")
    sem=asyncio.Semaphore(inflight); peak=cur=done=throttled=0
    async def one(i):
        nonlocal peak,cur,done,throttled
        async with sem:
            cur+=1; peak=max(peak,cur)
            try:
                if rate_limit and cur>rate_limit:
                    throttled+=1; await asyncio.sleep(latency*3)
                else:
                    await asyncio.sleep(latency)
                done+=1
            finally: cur-=1
    t=time.perf_counter(); await asyncio.gather(*[one(i) for i in range(n)])
    e=time.perf_counter()-t
    return {"inflight":inflight,"n":n,"elapsed_s":round(e,4),
            "throughput_per_s":round(n/e,1) if e>0 else 0.0,"peak":peak,"done":done,
            "throttled":throttled,"rate_limit_simulated":rate_limit}

def measure(cwd="."):
    if not isinstance(cwd, str) or not cwd.strip():
        raise ValueError(f"cwd must be a non-blank string, got {cwd!r}")
    waves=[asyncio.run(_wave(k)) for k in (1,5,10,25,50)]
    limited=[asyncio.run(_wave(50,rate_limit=r)) for r in (5,10,25)]
    base=waves[0]["throughput_per_s"]
    if base<=0:
        raise ValueError("base throughput unmeasured; speedup undefined")
    return {
      "cold_import":timed(f"{sys.executable} -c 'import modules.parallel50,modules.cost,modules.vessel_hardening'",cwd),
      "benchmark_cycle":timed(f"{sys.executable} benchmark.py",cwd),
      "waves":waves,"speedup_50_vs_1":round(waves[-1]["throughput_per_s"]/base,1),
      "provider_limit_simulation":limited,
      "shortest_gated_cycle_s":waves[-1]["elapsed_s"],
      "cost_usd":0.0,"cost_per_outcome_usd":0.0,
      "friction_notes":["CPU-bound capped by cores","provider real limits unmeasured (simulation only)","human-label wait dominates proof cycles"],
    }

def vessel_score(m):
    # components: throughput, cycle, cost, honesty caps
    if not isinstance(m, dict):
        raise ValueError(f"measurement must be a dict, got {m!r}")
    bench=m.get("benchmark_cycle")
    if not isinstance(bench, dict):
        raise ValueError("benchmark_cycle must be a dict with elapsed_s")
    rc=bench.get("rc")
    if isinstance(rc, bool) or not isinstance(rc, int) or rc!=0:
        raise ValueError(
            f"benchmark_cycle.rc must be exact int 0 (successful "
            f"measurement), got {rc!r}")
    speedup=_finite(m.get("speedup_50_vs_1"), "speedup_50_vs_1", lo=0)
    elapsed=_finite(bench.get("elapsed_s"), "benchmark_cycle.elapsed_s", lo=0)
    cost=_finite(m.get("cost_per_outcome_usd"), "cost_per_outcome_usd", lo=0)
    thru=min(100, speedup/50*100)
    cycle=90 if elapsed<2 else 60
    cost_score=100 if cost==0 else 70
    provider=50  # simulated only, unmeasured real
    return round(0.35*thru+0.25*cycle+0.2*cost_score+0.2*provider)

if __name__=="__main__":
    import json; m=measure(); print(json.dumps({**m,"vessel_friction_score":vessel_score(m)},indent=1))
