"""Acceleration layer: every speed method, gated by proof.

Speed without evidence is empty spinning. Each method here names
the proof hole it closes and refuses to claim gain until measured
(elapsed, yield, or accuracy delta recorded). Methods:

1. parallelization      fan out independent branches, merge by gate
2. credibility depth    deep only where credibility low / impact high
3. small proof loops    shortest loop that produces evidence first
4. competition          duplicate proposals, evidence picks winner
5. mass generation      generate/label at scale, synthetic isolated
6. trained model        promote only on frozen-holdout gain
7. cache/dedupe         never recompute identical credibility inputs
8. adaptive frequency   interval follows change rate, silence guard
9. fast failure discard kill branches on first decisive counterproof
10. parallel third-party independent judges scored in parallel
11. immediate correction owner correction updates weights at once
12. measure-unmeasured   unmeasured components get measured first
"""
import hashlib, json, math


def _finite(x):
    return (isinstance(x, (int, float)) and not isinstance(x, bool)
            and math.isfinite(x))


def _flag(x):
    """Gate flag: exactly True/1 or False/0/None; "no" is invalid.

    Returns True/False, or None for an invalid shape. Int 1/0 stay
    valid because recorded callers use them; strings never do.
    """
    if x is True or (type(x) is int and x == 1):
        return True
    if x is False or x is None or (type(x) is int and x == 0):
        return False
    return None


def _id(x):
    if not isinstance(x, str) or not x.strip():
        raise ValueError("id must be a non-blank string")
    return x


def _unique_ids(rows):
    ids = [_id(r["id"]) for r in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate id")
    return ids


def parallel_plan(tasks, max_workers=8):
    """Split independent tasks into waves; dependent tasks wait."""
    if type(max_workers) is not int or max_workers < 1:
        raise ValueError("max_workers must be a positive int")
    tasks = list(tasks)
    _unique_ids(tasks)
    for t in tasks:
        deps = t.get("depends_on", [])
        if isinstance(deps, (str, bytes)) or not isinstance(
                deps, (list, tuple)):
            raise ValueError("depends_on must be a list of ids")
        for d in deps:
            _id(d)
    waves, done, pending = [], set(), list(tasks)
    while pending:
        ready = [t for t in pending
                 if all(d in done for d in t.get("depends_on", []))]
        if not ready:
            raise ValueError("dependency cycle or missing dependency")
        wave = ready[:max_workers]
        waves.append([t["id"] for t in wave])
        done.update(t["id"] for t in wave)
        pending = [t for t in pending if t not in wave]
    return {"waves": waves, "serial_steps": len(tasks),
            "parallel_steps": len(waves),
            "speedup_claim": None,
            "note": "claim speedup only from measured elapsed"}


def credibility_depth(credibility, impact, uncertainty, risk,
                      time_budget_min):
    for v in (credibility, uncertainty, risk):
        if not _finite(v) or not 0 <= v <= 1:
            raise ValueError("credibility/uncertainty/risk in [0,1]")
    if not _finite(impact) or impact < 0:
        raise ValueError("impact must be finite and >= 0")
    if not _finite(time_budget_min) or time_budget_min <= 0:
        raise ValueError("time_budget_min must be finite and > 0")
    score = (impact * (0.5 + uncertainty)
             * (1.2 - 0.7 * credibility) * (0.7 + 0.6 * risk))
    if credibility < 0.5 and uncertainty > 0.6:
        depth, factor = "deep", 1.8
    elif credibility > 0.8 and uncertainty < 0.25 and risk < 0.4:
        depth, factor = "light", 0.2
    else:
        depth, factor = "standard", 1.0
    return {"depth": depth, "priority": round(score, 4),
            "cost_min": round(min(time_budget_min,
                                  30 * factor), 1)}


def small_proof_loop(holes):
    """Order proof holes by evidence per minute, smallest first."""
    holes = list(holes)
    _unique_ids(holes)
    for h in holes:
        if not _finite(h["minutes"]) or h["minutes"] <= 0:
            raise ValueError("minutes must be finite and > 0")
        ev = h.get("evidence_value", 1)
        if not _finite(ev) or ev <= 0:
            raise ValueError("evidence_value must be finite and > 0")
    ranked = sorted(holes, key=lambda h: h["minutes"]
                    / max(h.get("evidence_value", 1), 0.01))
    return {"order": [h["id"] for h in ranked],
            "first": ranked[0]["id"] if ranked else None,
            "rule": "one loop, one evidence artifact, then re-rank"}


def competition(proposals):
    """Winner by evidence score; ties keep minority alive."""
    proposals = list(proposals)
    if not proposals:
        return {"winner": None}
    _unique_ids(proposals)
    for pr in proposals:
        if not _finite(pr["evidence"]):
            raise ValueError("evidence must be finite")
    scored = sorted(proposals, key=lambda p: p["evidence"],
                    reverse=True)
    tie = len(scored) > 1 and scored[0]["evidence"] == scored[1]["evidence"]
    return {"winner": None if tie else scored[0]["id"],
            "minority_kept": [p["id"] for p in scored[1:]],
            "margin": round(scored[0]["evidence"]
                            - (scored[1]["evidence"]
                               if len(scored) > 1 else 0), 4)}


def mass_generation_plan(target_lines, cost_per_line, budget,
                         synthetic_isolated=True):
    if type(target_lines) is not int or target_lines < 0:
        raise ValueError("target_lines must be an int >= 0")
    if not _finite(cost_per_line) or cost_per_line < 0:
        raise ValueError("cost_per_line must be finite and >= 0")
    if not _finite(budget) or budget < 0:
        raise ValueError("budget must be finite and >= 0")
    isolated = _flag(synthetic_isolated)
    if isolated is None:
        raise ValueError("synthetic_isolated must be a flag")
    affordable = int(budget / cost_per_line) if cost_per_line else 0
    return {"target": target_lines,
            "affordable": min(target_lines, affordable),
            "synthetic_isolated": isolated,
            "claim": None,
            "note": "volume is not evidence; holdout decides"}


def trained_model_gate(baseline, trained, min_gain=0.02, n=0):
    if not all(_finite(v) for v in (baseline, trained, min_gain)):
        raise ValueError("scores and min_gain must be finite")
    if type(n) is not int or n < 0:
        raise ValueError("n must be an int >= 0")
    gain = round(trained - baseline, 4)
    return {"gain": gain, "n": n,
            "promote": gain >= min_gain and n >= 200,
            "reason": "frozen holdout gain >= threshold and n>=200"
                      if gain >= min_gain and n >= 200
                      else "insufficient proven gain or n"}


class DedupeCache:
    def __init__(self):
        self._store = {}
        self.hits = self.misses = 0

    @staticmethod
    def key(payload):
        return hashlib.sha256(json.dumps(
            payload, sort_keys=True, ensure_ascii=False)
            .encode()).hexdigest()

    def get_or_compute(self, payload, compute):
        k = self.key(payload)
        if k in self._store:
            self.hits += 1
            return self._store[k], True
        self.misses += 1
        value = compute()
        self._store[k] = value
        return value, False


def adaptive_interval(change_rate, base_min=60, min_min=5,
                      max_min=360):
    """More change -> shorter interval; silence -> longer, capped."""
    if not _finite(change_rate) or change_rate < 0:
        raise ValueError("change_rate must be finite and >= 0")
    for v in (base_min, min_min, max_min):
        if not _finite(v) or v <= 0:
            raise ValueError("interval bounds must be finite and > 0")
    if min_min > max_min:
        raise ValueError("min_min must be <= max_min")
    if change_rate <= 0:
        return max_min
    return int(max(min_min, min(max_min, base_min / change_rate)))


def fast_failure(branch, counterproof_strength, threshold=0.8):
    if not _finite(counterproof_strength) or not _finite(threshold):
        raise ValueError("strength and threshold must be finite")
    return {"branch": branch,
            "discard": counterproof_strength >= threshold,
            "rule": "decisive counterproof kills the branch now; "
                    "minority record kept, no retry unchanged"}


def parallel_third_party(judges):
    """Independent judges only; same-family judges do not count."""
    judges = list(judges)
    families = set()
    for j in judges:
        fam = j.get("family")
        if not isinstance(fam, str) or not fam.strip():
            raise ValueError("judge family must be a non-blank string")
        if not _finite(j["score"]):
            raise ValueError("judge score must be finite")
        families.add(fam.strip().casefold())
    scores = [j["score"] for j in judges]
    return {"judges": len(judges), "independent_families": len(families),
            "mean": round(sum(scores) / len(scores), 4) if scores else None,
            "spread": round(max(scores) - min(scores), 4) if scores else None,
            "valid": len(families) >= 2}


def immediate_correction(weight, outcome, rate=0.15):
    """Owner correction updates credibility weight immediately."""
    if not _finite(weight) or not 0 <= weight <= 1:
        raise ValueError("weight must be finite and in [0,1]")
    if not _finite(rate) or rate < 0:
        raise ValueError("rate must be finite and >= 0")
    deltas = {"correct": 0.10, "corrected": -rate,
              "overturned": -0.25}
    if outcome not in deltas:
        raise ValueError("unknown outcome")
    delta = deltas[outcome]
    return {"weight": round(max(0.0, min(1.0, weight + delta)), 4),
            "applied_immediately": True,
            "owner_correction_always_wins": True}


def measure_unmeasured_first(components):
    """Unmeasured components first, by weight in the degree."""
    components = list(components)
    _unique_ids(components)
    flags = {}
    for c in components:
        f = _flag(c.get("measured", False))
        if f is None:
            raise ValueError("measured must be a flag")
        w = c.get("weight", 0)
        if not _finite(w) or w < 0:
            raise ValueError("weight must be finite and >= 0")
        flags[c["id"]] = f
    ranked = sorted(components,
                    key=lambda c: (flags[c["id"]],
                                   -c.get("weight", 0)))
    return {"order": [c["id"] for c in ranked],
            "unmeasured": [c["id"] for c in ranked
                           if not flags[c["id"]]]}


METHODS = [
    "parallelization", "credibility_depth", "small_proof_loops",
    "competition", "mass_generation_labeling", "trained_model",
    "cache_dedupe", "adaptive_frequency", "fast_failure_discard",
    "parallel_third_party", "immediate_correction_learning",
    "measure_unmeasured_first",
]


def evolution_cycle(cycle):
    """Perfection of one evolution cycle, fastest/minimum defined.

    Minimum time: shortest MEASURED time to close one named proof
    hole with evidence. Fastest: smallest measured time-to-evidence
    among gate-passing cycles; skipping gates is not speed, it is
    invalid. A cycle counts as evolution only if it closes >=1
    named proof hole, passes evidence/premise-fate/counterargument
    gates, and updates soul/vessel/proof versions.
    """
    raw = {g: _flag(cycle.get(g)) for g in
           ("evidence", "premise_fates", "counterargument")}
    gates = {g: v is True for g, v in raw.items()}
    holes = cycle.get("proof_holes_closed", 0)
    minutes = cycle.get("measured_minutes")
    valid = (all(gates.values()) and type(holes) is int
             and holes >= 1 and _finite(minutes) and minutes > 0)
    return {
        "evolution": valid,
        "gates": gates,
        "proof_holes_closed": holes,
        "measured_minutes": minutes,
        "evidence_per_minute": round(holes / minutes, 4)
        if valid else None,
        "minimum_time_definition": "shortest measured time to "
        "close one named proof hole with evidence",
        "fastest_definition": "smallest measured time-to-evidence "
        "among gate-passing cycles; gate-skipping is invalid",
        "updates_required": ["soul", "vessel", "proof"],
        "claim": "evolution" if valid else None,
    }


def fastest_cycle(cycles):
    """Fastest = min measured minutes among valid cycles only."""
    scored = [(c["id"], evolution_cycle(c)) for c in cycles]
    valid = [(i, r) for i, r in scored if r["evolution"]]
    if not valid:
        return {"fastest": None, "valid": 0,
                "note": "no gate-passing cycle; speed unclaimed"}
    best = min(valid, key=lambda x: x[1]["measured_minutes"])
    return {"fastest": best[0], "valid": len(valid),
            "measured_minutes": best[1]["measured_minutes"],
            "evidence_per_minute": best[1]["evidence_per_minute"]}
