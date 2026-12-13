"""Standalone competition / holdout discipline. Stdlib only.

Mass generation + testing each candidate at alpha=0.05 manufactures
false discoveries (~21.6 per no-signal world of 432 tests, measured).
This module: multiple-comparison correction, split validation, and
one-time confirmation against a hash-frozen holdout.

    from holdout_discipline import bonferroni, benjamini_hochberg, ClaimRegistry
    bonferroni([0.01, 0.04, 0.2])            # [True, False, False] at alpha .05
    reg = ClaimRegistry()
    reg.register("extractor-v2", holdout_ids=["h1", "h2"])
    reg.confirm("extractor-v2", ["h1", "h2"], {"f1": 0.89})   # once only
    reg.confirm("extractor-v2", ["h1", "h2"], {"f1": 0.91})   # raises

Integrity (docs/111): invalid shapes must not become discoveries or
confirmations. P-values and alpha/q are finite probabilities (bool is
not a probability); a holdout is a non-empty set of non-blank ids; a
claim key is canonical (strip+casefold) so respelling it does not
buy a second confirmation; an empty result does not confirm and does
not consume the one confirmation. Holdout ids keep their case: they
are machine ids, and "H1" vs "h1" may be distinct items.
"""
from __future__ import annotations
import copy, hashlib, json, math, random


def _probability(value, name, allow_zero=False):
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or value < 0 or value > 1
            or (value == 0 and not allow_zero)):
        raise ValueError(f"{name} must be a finite probability"
                         f"{' in [0, 1]' if allow_zero else ' in (0, 1]'}"
                         f": {value!r}")
    return float(value)


def _pvalues(pvalues):
    return [_probability(p, "p-value", allow_zero=True) for p in pvalues]


def _canonical_ids(ids):
    """Ids as a set: str, stripped, deduplicated. Blank ids raise."""
    canonical = [str(i).strip() for i in ids]
    if any(not i for i in canonical):
        raise ValueError("holdout/tuning ids must be non-blank")
    return set(canonical)


def _claim_key(claim_key):
    key = str(claim_key).strip().casefold()
    if not key:
        raise ValueError("claim_key must be non-blank")
    return key


def _result_present(result):
    if result is None:
        return False
    if isinstance(result, str):
        return bool(result.strip())
    if isinstance(result, (dict, list, tuple, set)):
        return bool(result)
    return True  # 0 and False are results, not absence


def bonferroni(pvalues, alpha=0.05):
    pvalues = _pvalues(pvalues)
    alpha = _probability(alpha, "alpha")
    n = max(1, len(pvalues))
    return [p <= alpha / n for p in pvalues]


def benjamini_hochberg(pvalues, q=0.05):
    pvalues = _pvalues(pvalues)
    q = _probability(q, "q")
    n = len(pvalues)
    order = sorted(range(n), key=lambda i: pvalues[i])
    keep = [False] * n
    threshold_rank = 0
    for rank, i in enumerate(order, 1):
        if pvalues[i] <= q * rank / n:
            threshold_rank = rank
    for rank, i in enumerate(order, 1):
        if rank <= threshold_rank:
            keep[i] = True
    return keep


def expected_false_discoveries(n_tests, alpha=0.05):
    if (isinstance(n_tests, bool)
            or not isinstance(n_tests, (int, float))
            or not math.isfinite(n_tests) or n_tests < 0):
        raise ValueError(f"n_tests must be a finite count >= 0: {n_tests!r}")
    alpha = _probability(alpha, "alpha", allow_zero=True)
    return round(n_tests * alpha, 2)


def validate_split(tuning_ids, holdout_ids):
    """ok only for a non-empty holdout disjoint from tuning.

    An empty holdout confirms nothing, so it is not ok; blank ids
    are not ids. Identity is str+strip, matching the frozen hash,
    so 1 and "1" and " h1 " cannot slip past as distinct items.
    """
    try:
        tuning = _canonical_ids(tuning_ids)
        holdout = _canonical_ids(holdout_ids)
    except ValueError:
        return {"ok": False, "overlap": [],
                "tuning": 0, "holdout": 0}
    overlap = sorted(tuning & holdout)
    return {"ok": bool(holdout) and not overlap, "overlap": overlap,
            "tuning": len(tuning), "holdout": len(holdout)}


def no_signal_worlds(n_worlds=40, n_tests=432, alpha=0.05, seed=42):
    """Simulate pure-noise worlds: naive testing vs BH correction."""
    for name, value in (("n_worlds", n_worlds), ("n_tests", n_tests)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer: {value!r}")
    alpha = _probability(alpha, "alpha")
    rng = random.Random(seed)
    naive, corrected = [], []
    for _ in range(n_worlds):
        ps = [rng.random() for _ in range(n_tests)]
        naive.append(sum(p <= alpha for p in ps))
        corrected.append(sum(benjamini_hochberg(ps, alpha)))
    return {"worlds": n_worlds, "tests_per_world": n_tests,
            "naive_false_per_world": round(sum(naive) / n_worlds, 2),
            "bh_false_per_world": round(sum(corrected) / n_worlds, 2)}


def _hash_ids(ids):
    return hashlib.sha256(
        json.dumps(sorted(_canonical_ids(ids))).encode()).hexdigest()


class ClaimRegistry:
    """Freeze a claim against a holdout hash; confirm exactly once.
    Re-registering, swapping the holdout, or re-confirming raises:
    re-testing until it passes is selection, not confirmation."""

    def __init__(self):
        self.claims = {}

    def register(self, claim_key, holdout_ids):
        key = _claim_key(claim_key)
        if not _canonical_ids(holdout_ids):
            raise ValueError("holdout must contain at least one id")
        if key in self.claims:
            raise ValueError(f"claim already registered: {key}")
        self.claims[key] = {"holdout_hash": _hash_ids(holdout_ids),
                            "confirmed": False, "result": None}
        return self.claims[key]["holdout_hash"]

    def confirm(self, claim_key, holdout_ids, result):
        key = _claim_key(claim_key)
        c = self.claims.get(key)
        if c is None:
            raise KeyError(f"unregistered claim: {key}")
        if c["confirmed"]:
            raise ValueError("already confirmed once; further tests are selection")
        if _hash_ids(holdout_ids) != c["holdout_hash"]:
            raise ValueError("holdout changed since freeze")
        if not _result_present(result):
            # Refused before marking confirmed: an empty result is
            # not a confirmation and must not burn the one shot.
            raise ValueError("confirmation result must be present")
        c["confirmed"] = True
        c["result"] = copy.deepcopy(result)
        return copy.deepcopy(result)
