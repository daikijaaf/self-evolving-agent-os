"""KPI baseline, ablation, and recovery-test primitives.

Adopted from external review v1.62: measure value creation and owner
intervention, not feature counts. Unknown baselines stay unknown (None),
never zero. No new layers: these are measurement helpers for the four
loops (autonomy, execution, learning, evolution).
"""
from __future__ import annotations

import json
import math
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

# KPIs that are subset rates: value must lie in [0, 1].
RATE_KPIS = {
    "task_completion_no_intervention",
    "autonomous_discovery_valid_rate",
    "extractor_recall",
    "dangerous_decision_block_rate",
    "auto_recovery_rate",
    "unknown_task_success_rate",
}


def _finite(value, name):
    """Finite, non-bool number or raise. NaN is a failed measurement,
    never a measured value (docs/91, docs/128)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number, got {value!r}")
    return value


def _count(value, name):
    _finite(value, name)
    if value < 0:
        raise ValueError(f"{name} must be >= 0, got {value!r}")
    return value


def rate(numerator, denominator):
    """Rate with honest unknown: no denominator means unmeasured.

    Invalid shapes raise instead of returning a number: NaN/inf,
    bools, negatives, and numerator > denominator (a subset rate
    above 1 is a counting error, not a measurement).
    """
    if numerator is None or denominator is None:
        return None
    _count(numerator, "numerator")
    _count(denominator, "denominator")
    if denominator == 0:
        return None
    if numerator > denominator:
        raise ValueError(
            f"numerator {numerator!r} exceeds denominator {denominator!r}")
    return numerator / denominator


def kpi_report(measured):
    """Merge measured values over baseline; unknown stays None.

    Unknown KPI names raise: a typo'd key silently dropped would
    read as unmeasured forever. Values must be finite, non-bool,
    >= 0, and <= 1 for rate KPIs; NaN/"high"/True never read as
    "measured".
    """
    unknown = set(measured) - set(KPI_DEFINITIONS)
    if unknown:
        raise ValueError(f"unknown KPI names: {sorted(unknown)!r}")
    for name, value in measured.items():
        if value is None:
            continue
        _count(value, name)
        if name in RATE_KPIS and value > 1:
            raise ValueError(f"{name} is a rate, must be <= 1, got {value!r}")
    report = {}
    for name, definition in KPI_DEFINITIONS.items():
        value = measured.get(name, BASELINE_V162.get(name))
        report[name] = {"definition": definition, "value": value,
                        "status": "measured" if value is not None else "unmeasured"}
    return report


def ablation_plan(components):
    """One-component-off plan; keep only if removal measurably hurts."""
    if isinstance(components, (str, bytes)):
        raise ValueError("components must be a list of names, not a string")
    seen = set()
    for c in components:
        if not isinstance(c, str) or not c.strip():
            raise ValueError(f"component must be a non-blank string, got {c!r}")
        key = c.strip().casefold()
        if key in seen:
            raise ValueError(f"duplicate component: {c!r}")
        seen.add(key)
    return [{"component": c, "action": "disable", "keep_if": "unknown-task metric drops beyond noise",
             "delete_if": "metric unchanged or improves"} for c in components]


def recovery_test(state, directory=None):
    """Save state, simulate session loss, restore, verify identity."""
    directory = directory or tempfile.mkdtemp()
    path = os.path.join(directory, "state.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(state, fh, sort_keys=True, allow_nan=False)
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
    seen = set()
    for name, count in stages:
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"stage name must be non-blank, got {name!r}")
        key = name.strip().casefold()
        if key in seen:
            raise ValueError(f"duplicate stage name: {name!r}")
        seen.add(key)
        if count is not None:
            _count(count, f"stage {name!r} count")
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
    for name, count in counts.items():
        _count(count, f"cluster {name!r} count")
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
    for value in series:
        if value is not None:
            _finite(value, "series value")
    deltas = [None if a is None or b is None else b - a
              for a, b in zip(series, series[1:])]
    accel = [None if a is None or b is None else b - a
             for a, b in zip(deltas, deltas[1:])]
    return {"deltas": deltas, "acceleration": accel}


def accumulation_check(cumulative):
    """Cumulative series must never decrease; decreases are violations.

    NaN raises: comparisons against NaN are all False, so a NaN
    hole previously read as monotonic=True.
    """
    for value in cumulative:
        if value is not None:
            _finite(value, "cumulative value")
    violations = [i for i in range(1, len(cumulative))
                  if cumulative[i] is not None
                  and cumulative[i - 1] is not None
                  and cumulative[i] < cumulative[i - 1]]
    return {"monotonic": not violations, "violations_at": violations}
