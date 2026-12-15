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

Integrity (docs/111, docs/142): invalid shapes must not become
discoveries or confirmations. P-values and alpha/q are finite
probabilities (bool is not a probability); a holdout is a non-empty
set of non-blank ids given as a collection, never a bare string
(which would iterate per character); id and claim identity is
NFKC + format-char strip (claim also casefold) so respelling does
not evade overlap or buy a second confirmation; an empty or
non-finite result does not confirm and does not consume the one
confirmation; the registry state is private, claims returns a
copy. Holdout ids keep their case: they are machine ids, and "H1"
vs "h1" may be distinct items.
"""
from __future__ import annotations
import copy, hashlib, json, math, random, unicodedata


def _probability(value, name, allow_zero=False):
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or value < 0 or value > 1
            or (value == 0 and not allow_zero)):
        raise ValueError(f"{name} must be a finite probability"
                         f"{' in [0, 1]' if allow_zero else ' in (0, 1]'}"
                         f": {value!r}")
    return float(value)


def _pvalues(pvalues):
    if isinstance(pvalues, (str, bytes, dict)) or pvalues is None:
        raise ValueError("p-values must be a collection of probabilities")
    return [_probability(p, "p-value", allow_zero=True) for p in pvalues]


def _canon_text(text):
    # docs/142: identity is NFKC + format-char strip, so zero-width,
    # fullwidth and decomposed spellings are the same id/claim.
    return "".join(ch for ch in unicodedata.normalize("NFKC", text)
                   if unicodedata.category(ch) != "Cf").strip()


def _canonical_ids(ids):
    """Ids as a set: str/int, canonical, deduplicated.

    A bare string is one id spelled out, not a collection: iterating
    it per character let tuning="h1" pass as disjoint from ["h1"].
    None/bool/float are not ids (str() coercion invented "None")."""
    if isinstance(ids, (str, bytes, dict)) or ids is None:
        raise ValueError("ids must be a collection of ids, not a bare value")
    canonical = []
    for i in ids:
        if isinstance(i, bool) or not isinstance(i, (str, int)):
            raise ValueError(f"holdout/tuning ids must be str or int: {i!r}")
        canonical.append(_canon_text(str(i)))
    if any(not i for i in canonical):
        raise ValueError("holdout/tuning ids must be non-blank")
    return set(canonical)


def _claim_key(claim_key):
    if not isinstance(claim_key, str):
        raise ValueError("claim_key must be text")
    key = _canon_text(claim_key).casefold()
    if not key:
        raise ValueError("claim_key must be non-blank")
    return key


def _result_present(result):
    # A NaN/inf/blank/None leaf is a failed measurement, not a
    # result: {"f1": nan} confirmed before docs/142.
    if result is None:
        return False
    if isinstance(result, float):
        return math.isfinite(result)
    if isinstance(result, str):
        return bool(_canon_text(result))
    if isinstance(result, dict):
        return bool(result) and all(
            _result_present(v) for v in result.values())
    if isinstance(result, (list, tuple, set)):
        return bool(result) and all(_result_present(v) for v in result)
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
    if isinstance(n_tests, bool) or not isinstance(n_tests, int) \
            or n_tests < 0:
        raise ValueError(f"n_tests must be an integer count >= 0: {n_tests!r}")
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
    except (ValueError, TypeError):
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
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError(f"seed must be an integer: {seed!r}")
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
        self._claims = {}

    @property
    def claims(self):
        # Copy: mutating the returned dict must not reset the
        # one confirmation or swap the frozen hash (docs/142).
        return copy.deepcopy(self._claims)

    def register(self, claim_key, holdout_ids):
        key = _claim_key(claim_key)
        if not _canonical_ids(holdout_ids):
            raise ValueError("holdout must contain at least one id")
        if key in self._claims:
            raise ValueError(f"claim already registered: {key}")
        self._claims[key] = {"holdout_hash": _hash_ids(holdout_ids),
                            "confirmed": False, "result": None}
        return self._claims[key]["holdout_hash"]

    def confirm(self, claim_key, holdout_ids, result):
        key = _claim_key(claim_key)
        c = self._claims.get(key)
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
