"""Remaining-proof gates: measure what is measurable, refuse proxy inflation.

Strict evolution: a claim moves only on independent, falsifiable evidence.
Human labels, real-chat precision, link hit rate and happiness cannot be
raised by proxy/synthetic/third-party judging.

claim_allowed has ONE definition, in proxy_labels (docs/113); this module
re-exports it. The copy that lived here was looser (no canonicalization,
human_gold missing from the forbidden set, n=NaN/True/inf counted as
evidence), so the same claim was allowed or refused depending on which
module the caller imported (docs/118).
"""
from __future__ import annotations

import math

from proxy_labels import PROXY_FORBIDDEN_CLAIMS, claim_allowed  # noqa: F401

# Back-compat name; same set object as the one definition.
PROXY_FORBIDDEN = PROXY_FORBIDDEN_CLAIMS


def _valid_count(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def short_prediction_ok(horizon_days: float, resolvable: bool) -> bool:
    """Only 1-7 day, binary-resolvable predictions enter calibration."""
    if resolvable is not True:
        return False
    if isinstance(horizon_days, bool) or not isinstance(
            horizon_days, (int, float)):
        return False
    return math.isfinite(horizon_days) and 1 <= horizon_days <= 7


def calibration_bins(pairs):
    """pairs: (predicted_prob, outcome 0/1). Returns bins + Brier or None.

    A pair outside the probability/outcome domain raises instead of
    being dropped or scored: p=2,y=2 previously scored a perfect
    Brier 0.0 in no bin, and p=NaN poisoned the aggregate. Dropping
    invalid pairs silently would manufacture a cleaner score.
    """
    pairs = list(pairs)
    if not pairs:
        return {"n": 0, "brier": None, "bins": []}
    for p, y in pairs:
        if (isinstance(p, bool) or not isinstance(p, (int, float))
                or not math.isfinite(p) or not 0 <= p <= 1):
            raise ValueError(f"predicted_prob outside [0,1]: {p!r}")
        if isinstance(y, bool) or y not in (0, 1):
            raise ValueError(f"outcome not 0/1: {y!r}")
    brier = sum((p - y) ** 2 for p, y in pairs) / len(pairs)
    bins = []
    for lo in (0.0, 0.25, 0.5, 0.75):
        sel = [(p, y) for p, y in pairs if lo <= p < lo + 0.25 or (lo == 0.75 and p == 1.0)]
        bins.append({"lo": lo, "n": len(sel),
                     "mean_pred": round(sum(p for p, _ in sel) / len(sel), 4) if sel else None,
                     "rate": round(sum(y for _, y in sel) / len(sel), 4) if sel else None})
    return {"n": len(pairs), "brier": round(brier, 4), "bins": bins}


def credibility_calibration(records):
    """records: (credibility, correct 0/1). Unmeasured stays None, never 0."""
    return calibration_bins(records)


def link_hit_rate(correct: int, incorrect: int):
    if not _valid_count(correct) or not _valid_count(incorrect):
        return None  # invalid counts are unmeasured, never a rate
    total = correct + incorrect
    if total == 0 or correct == 0:
        return None  # unidentifiable without recorded correct outcomes
    return round(correct / total, 4)


def queue_completeness(total: int, missing_due: int, missing_source: int) -> dict:
    if (not _valid_count(total) or total <= 0
            or not _valid_count(missing_due)
            or not _valid_count(missing_source)
            or missing_due > total or missing_source > total):
        return {"due_complete": None, "source_complete": None}
    return {"due_complete": round(1 - missing_due / total, 4),
            "source_complete": round(1 - missing_source / total, 4)}


def happiness_proxy(validated: int):
    if not _valid_count(validated) or validated == 0:
        return None
    return validated
