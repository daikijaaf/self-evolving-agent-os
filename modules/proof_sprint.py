"""15-minute proof sprint: parallel proof, no inflated degree.

Owner instruction: accelerate proof, doable in 15 minutes, budget
up to $50. This module makes the sprint executable and honest:
all proof components run in parallel waves (inflight up to 50),
spend is ledgered against a hard cap, proxy/third-party labels
never count as human gold, and the degree only moves when a
component score is backed by frozen, leakage-audited evidence.
"""
import math, re, time, unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed

TIME_BUDGET_S = 900          # 15 minutes, hard
BUDGET_CAP_USD = 50.0        # owner-authorized cap for the sprint
MAX_INFLIGHT = 50

# Proof components and weights (docs/39). Score 0-100 each.
COMPONENTS = {
    "synthetic": 0.12, "holdout_discipline": 0.13,
    "real_chat": 0.20, "human_gold": 0.15,
    "calibration": 0.15, "paraphrase": 0.10,
    "japanese": 0.10, "trained_synthetic": 0.05,
}
BASELINE = {"synthetic": 70, "holdout_discipline": 75,
            "real_chat": 0, "human_gold": 4, "calibration": 1,
            "paraphrase": 50, "japanese": 49,
            "trained_synthetic": 40}   # degree 31 (docs/39-42)


class BudgetExceeded(Exception):
    pass


def _finite(x):
    return (isinstance(x, (int, float)) and not isinstance(x, bool)
            and math.isfinite(x))


def canonical_id(x):
    """Identity for components/evidence kinds: formatting variants
    (case, spaces, hyphens, fullwidth, zero-width) are one identity,
    so a respelling cannot evade the proxy guard (docs/124)."""
    if not isinstance(x, str):
        return ""
    x = unicodedata.normalize("NFKC", x)
    x = "".join(c for c in x if unicodedata.category(c) != "Cf")
    return re.sub(r"[\s\-/]+", "_", x.strip().casefold()).strip("_")


class SprintLedger:
    def __init__(self, cap_usd=BUDGET_CAP_USD):
        if not _finite(cap_usd) or cap_usd < 0:
            raise ValueError("cap must be a finite non-negative number")
        self.cap = cap_usd
        self.spent = 0.0
        self.entries = []

    def spend(self, usd, what):
        # NaN spend/cap made every comparison False (cap inverted);
        # negative spend manufactured headroom. Both refused.
        if not _finite(usd) or usd < 0:
            raise ValueError("spend must be a finite non-negative number")
        if not isinstance(what, str) or not what.strip():
            raise ValueError("spend needs a named purpose")
        if self.spent + usd > self.cap:
            raise BudgetExceeded(
                f"{what}: ${usd} would exceed cap ${self.cap}")
        self.spent += usd
        self.entries.append({"usd": usd, "what": what})
        return self.spent


def sprint_plan():
    """Minute-by-minute plan fitting the 15-minute budget."""
    return [
        {"min": "0-2", "wave": "inventory+freeze",
         "work": "hash-freeze suites/packs, leakage audit, "
                 "all-data inventory aggregates"},
        {"min": "2-8", "wave": "parallel-measure",
         "work": "inflight<=50: real-chat yield proxy, Japanese, "
                 "paraphrase semi-blind, prediction non-circular, "
                 "link hit-rate proxy, trained-model eval, "
                 "third-party proxy judges (synthetic only)"},
        {"min": "8-11", "wave": "adjudicate",
         "work": "premise fates, proxy-vs-human separation, "
                 "degree recompute, weakest-link cap"},
        {"min": "11-15", "wave": "reflect",
         "work": "tests, anonymization grep, commit+push, "
                 "soul/memory/skill update, elapsed+estimate"},
    ]


def run_parallel(jobs, max_inflight=MAX_INFLIGHT,
                 time_budget_s=TIME_BUDGET_S):
    """jobs: {name: callable()->result}. Returns results+timing.
    Failures are recorded, never hidden; overruns are flagged."""
    if (not isinstance(max_inflight, int)
            or isinstance(max_inflight, bool)
            or not 1 <= max_inflight <= MAX_INFLIGHT):
        raise ValueError(f"max_inflight must be int 1..{MAX_INFLIGHT}")
    if not _finite(time_budget_s) or time_budget_s <= 0:
        raise ValueError("time_budget_s must be finite and positive")
    start = time.time()
    results, errors = {}, {}
    with ThreadPoolExecutor(max_workers=max_inflight) as ex:
        futs = {ex.submit(fn): name for name, fn in jobs.items()}
        for fut in as_completed(futs):
            name = futs[fut]
            try:
                results[name] = fut.result()
            except Exception as e:  # recorded, not swallowed
                errors[name] = f"{type(e).__name__}: {e}"
    elapsed = time.time() - start
    return {"results": results, "errors": errors,
            "elapsed_s": round(elapsed, 3),
            "within_15min": elapsed <= time_budget_s,
            "jobs": len(jobs), "max_inflight": max_inflight}


def recompute_degree(scores):
    """scores: component->0..100, evidence-backed only.
    Unknown components keep baseline; proxy labels cannot raise
    human_gold or real_chat (enforced by caller contract here:
    those two only move with human-labeled evidence flag)."""
    if not isinstance(scores, dict):
        raise ValueError("scores must be a dict")
    merged = dict(BASELINE)
    seen = set()
    for k, v in scores.items():
        ck = canonical_id(k)
        if ck not in COMPONENTS:
            raise KeyError(f"unknown component {k}")
        if ck in seen:
            raise ValueError(f"duplicate component {ck}")
        seen.add(ck)
        if not _finite(v) or not 0 <= v <= 100:
            raise ValueError(f"{k} score out of range")
        merged[ck] = v
    degree = sum(merged[k] * w for k, w in COMPONENTS.items())
    weakest = min(merged, key=lambda k: merged[k])
    return {"degree": round(degree), "raw": round(degree, 2),
            "components": merged, "weakest": weakest,
            "claim_cap": merged[weakest] / 100.0}


def proxy_guard(component, evidence_kind):
    """Proxy/third-party/synthetic evidence never raises the
    human-evidence components. Returns allowed bool + reason."""
    comp, kind = canonical_id(component), canonical_id(evidence_kind)
    if comp not in COMPONENTS:
        return (False, f"unknown component {component!r}: unmeasured")
    if not kind:
        return (False, "blank evidence kind: unmeasured")
    if comp in ("human_gold", "real_chat") and kind != "human_labeled":
        return (False, f"{evidence_kind} cannot raise {comp}; "
                       "human labels required")
    if comp == "calibration" and kind != "resolved_outcomes":
        return (False, "calibration needs resolved outcomes")
    return (True, "evidence kind matches component")
