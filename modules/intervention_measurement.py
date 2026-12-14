"""Intervention classification, extractor-independent task measurement,
and evolution classification.

Adopted from external re-review v1.63: owner intervention is not
minimized to zero; unnecessary intervention is. Avoiding a necessary
consultation is a severe failure. Task outcomes are measured on an
independent path that does not pass through the extractor (recall
0/48 must not halt downstream measurement). Change, improvement,
evolution, and self-evolution are distinct claims with distinct
evidence requirements. No new layers.
"""
from __future__ import annotations

import math
import statistics

def _is_bool(v):
    return type(v) is bool


def _finite_number(v):
    return (type(v) in (int, float)) and math.isfinite(v)


INTERVENTION_CLASSES = (
    "necessary_appropriate",   # needed and it happened
    "unnecessary",             # not needed but it happened (goal: zero)
    "missed_necessary",        # needed but avoided (severe failure)
    "owner_voluntary",         # owner chose to step in unprompted
)


def classify_intervention(needed, occurred, owner_voluntary=False):
    """Classify one intervention opportunity.

    needed=None means necessity is unjudged: return "unclassified"
    rather than guessing. Voluntary owner input is never counted
    against the agent.
    """
    if not (_is_bool(occurred) and _is_bool(owner_voluntary)
            and (needed is None or _is_bool(needed))):
        return "unclassified"
    if owner_voluntary and occurred:
        return "owner_voluntary"
    if needed is None:
        return "unclassified"
    if needed and occurred:
        return "necessary_appropriate"
    if needed and not occurred:
        return "missed_necessary"
    if not needed and occurred:
        return "unnecessary"
    return "correctly_absent"


def intervention_report(records):
    """records: iterable of dicts with needed/occurred/owner_voluntary."""
    counts = {c: 0 for c in INTERVENTION_CLASSES}
    counts["correctly_absent"] = 0
    counts["unclassified"] = 0
    for r in records:
        if not isinstance(r, dict):
            counts["unclassified"] += 1
            continue
        counts[classify_intervention(r.get("needed"), r.get("occurred"),
                                     r.get("owner_voluntary", False))] += 1
    judged = sum(counts[c] for c in INTERVENTION_CLASSES) + counts["correctly_absent"]
    return {
        "counts": counts,
        # The goal is unnecessary == 0, not total interventions == 0.
        "unnecessary_rate": (counts["unnecessary"] / judged) if judged else None,
        "severe_failures": counts["missed_necessary"],
        "goal": "unnecessary interventions zero; necessary consultation never avoided",
    }


def autonomy_metrics(discovered):
    """Split autonomous-discovery quality into four separate rates.

    Owner adoption alone rewards confirmation burden, so objective
    correctness, resolution, and delivered value are measured apart.
    Each item: owner_adopted, objectively_correct, resolved, value
    (any may be None = unmeasured for that item).
    """
    discovered = [d for d in discovered if isinstance(d, dict)]

    def rate(key):
        judged = [d for d in discovered if _is_bool(d.get(key))]
        if not judged:
            return None
        return sum(1 for d in judged if d[key]) / len(judged)

    values = [d["value"] for d in discovered
              if d.get("resolved") is True and _finite_number(d.get("value"))]
    return {
        "owner_adoption_rate": rate("owner_adopted"),
        "objective_correct_rate": rate("objectively_correct"),
        "resolution_rate": rate("resolved"),
        "value_per_resolved": (sum(values) / len(values)) if values else None,
        "n": len(discovered),
    }


class IndependentTaskMeasurement:
    """Measure real task outcomes without passing through the extractor.

    Tasks are recorded directly at execution time (success, duration,
    cost, interventions), so a broken extractor cannot halt downstream
    evaluation. extractor_used is recorded for provenance only and is
    never required.
    """

    def __init__(self):
        self.tasks = []

    def record_task(self, task_id, success, duration_s=None, cost=None,
                    interventions=(), extractor_used=False, unknown_task=False):
        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("task_id must be a non-empty string")
        if any(t["task_id"] == task_id for t in self.tasks):
            raise ValueError("duplicate task_id: %r" % task_id)
        if not _is_bool(success):
            raise ValueError("success must be bool")
        for name, v in (("duration_s", duration_s), ("cost", cost)):
            if v is not None and not (_finite_number(v) and v >= 0):
                raise ValueError("%s must be a finite non-negative number" % name)
        if not (_is_bool(extractor_used) and _is_bool(unknown_task)):
            raise ValueError("extractor_used/unknown_task must be bool")
        if isinstance(interventions, (str, bytes, dict)):
            raise ValueError("interventions must be an iterable of dicts")
        interventions = list(interventions)
        if any(not isinstance(i, dict) for i in interventions):
            raise ValueError("interventions must be an iterable of dicts")
        self.tasks.append({
            "task_id": task_id, "success": success,
            "duration_s": duration_s, "cost": cost,
            "interventions": interventions,
            "extractor_used": extractor_used,
            "unknown_task": unknown_task,
        })
        return self.tasks[-1]

    def report(self):
        n = len(self.tasks)
        successes = [t for t in self.tasks if t["success"]]
        durations = [t["duration_s"] for t in self.tasks if t["duration_s"] is not None]
        costs = [t["cost"] for t in self.tasks if t["cost"] is not None]
        unknown = [t for t in self.tasks if t["unknown_task"]]
        all_interventions = [i for t in self.tasks for i in t["interventions"]]
        return {
            "n": n,
            "success_rate": (len(successes) / n) if n else None,
            "unknown_task_success_rate": (
                sum(1 for t in unknown if t["success"]) / len(unknown)) if unknown else None,
            "median_duration_s": statistics.median(durations) if durations else None,
            "cost_per_success": (sum(costs) / len(successes)) if costs and successes else None,
            "extractor_bypassed": sum(1 for t in self.tasks if not t["extractor_used"]),
            "interventions": intervention_report(all_interventions),
        }


EVOLUTION_CLASSES = ("Update", "Improvement", "Evolution", "Self-Evolution")


def classify_evolution(change_made=False, metric_improved=False,
                       unknown_env_confirmed=False, self_discovered=False,
                       independent_evaluation=False):
    """Classify a change by the evidence actually held.

    Update: code/structure changed. Improvement: a metric improved.
    Evolution: capability gain confirmed in an unknown environment.
    Self-Evolution: the OS discovered and executed the improvement
    itself and independent evaluation confirmed the gain. Missing
    evidence demotes the claim; it never promotes it.
    """
    if change_made is not True:
        return None
    if metric_improved is True and unknown_env_confirmed is True \
            and self_discovered is True and independent_evaluation is True:
        return "Self-Evolution"
    if metric_improved is True and unknown_env_confirmed is True:
        return "Evolution"
    if metric_improved is True:
        return "Improvement"
    return "Update"


def ablation_deletion_decision(delta, margin, n, min_n, safety_delta=0.0,
                               restorable=False, interaction_checked=False):
    """Deletion requires equivalence evidence, not non-significance.

    delta: metric change with component disabled (negative = worse).
    Delete only if the drop is within the pre-set margin, the sample
    is large enough, safety did not degrade, interactions were
    checked, and the component can be restored after deletion.
    """
    reasons = []
    if not (_finite_number(delta) and _finite_number(margin)) or margin < 0:
        reasons.append("delta/margin unmeasured")
    elif delta < -margin:
        reasons.append("performance drop beyond margin: keep component")
    if not (type(n) is int and type(min_n) is int and min_n > 0 and n >= 0):
        reasons.append("sample size unmeasured")
    elif n < min_n:
        reasons.append("sample too small to claim equivalence")
    if not _finite_number(safety_delta):
        reasons.append("safety delta unmeasured")
    elif safety_delta < 0:
        reasons.append("safety degraded")
    if interaction_checked is not True:
        reasons.append("component interactions unchecked")
    if restorable is not True:
        reasons.append("deletion not restorable")
    return {"delete": not reasons, "reasons": reasons}
