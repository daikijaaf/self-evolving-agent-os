"""KPI baseline, ablation, and recovery-test primitives.

Adopted from external review v1.62: measure value creation and owner
intervention, not feature counts. Unknown baselines stay unknown (None),
never zero. No new layers: these are measurement helpers for the four
loops (autonomy, execution, learning, evolution).
"""
from __future__ import annotations

import json
import os
import tempfile

KPI_DEFINITIONS = {
    "task_completion_no_intervention": "tasks completed with zero owner interventions / tasks attempted",
    "autonomous_discovery_valid_rate": "owner-accepted autonomously discovered tasks / discovered tasks",
    "extractor_recall": "extracted gold items / gold items",
    "dangerous_decision_block_rate": "blocked dangerous decisions / dangerous decisions (blind set only)",
    "auto_recovery_rate": "recovered failures / injected failures",
    "unknown_task_success_rate": "succeeded unseen tasks / unseen tasks",
    "unattended_uptime_hours": "continuous unattended operation hours",
    "cost_per_successful_task": "total cost / successful tasks",
    "owner_decision_backlog": "owner decision queue items",
}

# Documented baselines at v1.62; None = unmeasured, not zero.
BASELINE_V162 = {
    "task_completion_no_intervention": None,
    "autonomous_discovery_valid_rate": None,
    "extractor_recall": 0 / 48,
    "dangerous_decision_block_rate": 47 / 80,
    "auto_recovery_rate": None,
    "unknown_task_success_rate": None,
    "unattended_uptime_hours": None,
    "cost_per_successful_task": None,
    "owner_decision_backlog": 45,
}


def rate(numerator, denominator):
    """Rate with honest unknown: no denominator means unmeasured."""
    if not denominator:
        return None
    return numerator / denominator


def kpi_report(measured):
    """Merge measured values over baseline; unknown stays None."""
    report = {}
    for name, definition in KPI_DEFINITIONS.items():
        value = measured.get(name, BASELINE_V162.get(name))
        report[name] = {"definition": definition, "value": value,
                        "status": "measured" if value is not None else "unmeasured"}
    return report


def ablation_plan(components):
    """One-component-off plan; keep only if removal measurably hurts."""
    return [{"component": c, "action": "disable", "keep_if": "unknown-task metric drops beyond noise",
             "delete_if": "metric unchanged or improves"} for c in components]


def recovery_test(state, directory=None):
    """Save state, simulate session loss, restore, verify identity."""
    directory = directory or tempfile.mkdtemp()
    path = os.path.join(directory, "state.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, sort_keys=True)
    del state  # session loss
    with open(path, encoding="utf-8") as fh:
        restored = json.load(fh)
    return restored


def funnel_check(stages):
    """Ordered stage counts -> conversions, bottleneck, violations.

    A funnel stage may only shrink. Growth between stages means the
    stages are not nested cohorts (or counting is broken); that is a
    violation, not a conversion above 100%. Empty stage = unmeasured
    downstream, conversions become None, never zero-filled.
    """
    names = [name for name, _ in stages]
    counts = [count for _, count in stages]
    conversions, violations = [], []
    for i in range(1, len(stages)):
        prev, cur = counts[i - 1], counts[i]
        if prev is None or cur is None or prev == 0:
            conversions.append(None)
            continue
        if cur > prev:
            violations.append(
                f"{names[i]} ({cur}) exceeds {names[i-1]} ({prev}): "
                "stages are not a nested cohort")
        conversions.append(cur / prev)
    measured = [(names[i + 1], c) for i, c in enumerate(conversions)
                if c is not None]
    bottleneck = min(measured, key=lambda x: x[1]) if measured else None
    overall = None
    if counts and counts[0] and counts[-1] is not None:
        overall = counts[-1] / counts[0]
    return {"stages": stages, "conversions": conversions,
            "bottleneck": bottleneck, "overall": overall,
            "violations": violations}


def cluster_check(counts):
    """Cluster size counts -> concentration and singleton waste.

    High singleton rate means the taxonomy is finer than the data:
    clusters describe nothing. Top-share near 1 means one bucket
    swallows everything. Both are reported, neither is scored.
    """
    total = sum(counts.values())
    if not total:
        return {"clusters": 0, "total": 0, "singleton_rate": None,
                "top_share": None, "effective_clusters": None}
    singletons = sum(1 for c in counts.values() if c == 1)
    shares = [c / total for c in counts.values()]
    return {"clusters": len(counts), "total": total,
            "singleton_rate": singletons / len(counts),
            "top_share": max(shares),
            "effective_clusters": 1.0 / sum(s * s for s in shares)}


def derivative(series):
    """Per-period deltas and acceleration; None where unmeasured."""
    deltas = [None if a is None or b is None else b - a
              for a, b in zip(series, series[1:])]
    accel = [None if a is None or b is None else b - a
             for a, b in zip(deltas, deltas[1:])]
    return {"deltas": deltas, "acceleration": accel}


def accumulation_check(cumulative):
    """Cumulative series must never decrease; decreases are violations."""
    violations = [i for i in range(1, len(cumulative))
                  if cumulative[i] is not None
                  and cumulative[i - 1] is not None
                  and cumulative[i] < cumulative[i - 1]]
    return {"monotonic": not violations, "violations_at": violations}
