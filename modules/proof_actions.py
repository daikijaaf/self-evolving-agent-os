"""Proof actions: close named proof holes, nothing else.

Freeze rule (v1.45): new vessel work must name the proof gap it
closes. This module exists only for three gaps from docs/39:
calibration (2/200 resolved), blind paraphrase (semi-blind 10/20,
not blind), field traces (dimension/lateral yield unmeasured).
It adds no capability claim; it makes weak evidence measurable
and refuses to score what cannot be resolved honestly.

Integrity (v1.135, docs/132): a failed measurement must never
read as a good score. Before this, calibration_error returned
0.0 (perfect calibration) for NaN probabilities, probabilities
above 1, and bins <= 0, because every degenerate pair fell in no
bucket; wilson(NaN, n) returned the full (0, 1) interval and
wilson with negative n returned an inverted interval;
prediction_eligibility accepted horizon_passed="no", a blank
due date, and basis respellings ("Overdue", zero-width) evaded
the circular-basis refusal; field_trace reported yields above
1 and negative rates; proof_degree reported degree 500 and,
with a negative weight, -70. Now every numeric entry point
requires finite non-bool values in range and raises otherwise;
eligibility keeps the safest verdict (a reason, never a crash
or a silent pass) with canonical basis identity. Valid shapes
are unchanged.
"""
import hashlib
import json
import math
import unicodedata


def _finite(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite non-bool number")
    return float(value)


def _count(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative int")
    return value


def _pairs(pairs):
    if isinstance(pairs, (str, bytes, dict)):
        raise ValueError("pairs must be an iterable of (p, y)")
    out = []
    for pair in pairs:
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise ValueError("each pair must be (p, y)")
        p = _finite(pair[0], "p")
        y = _finite(pair[1], "y")
        if not 0.0 <= p <= 1.0:
            raise ValueError("p must be in [0, 1]")
        if y not in (0.0, 1.0):
            raise ValueError("y must be 0 or 1")
        out.append((p, y))
    return out


def _canon(text):
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text
                   if unicodedata.category(c) != "Cf")
    return text.strip().casefold()


# --- calibration -------------------------------------------------

def brier(pairs):
    pairs = _pairs(pairs)
    if not pairs:
        return None
    return sum((p - y) ** 2 for p, y in pairs) / len(pairs)


def log_loss(pairs, eps=1e-9):
    pairs = _pairs(pairs)
    eps = _finite(eps, "eps")
    if not 0.0 < eps < 0.5:
        raise ValueError("eps must be in (0, 0.5)")
    if not pairs:
        return None
    return -sum(y * math.log(max(p, eps)) +
                (1 - y) * math.log(max(1 - p, eps))
                for p, y in pairs) / len(pairs)


def calibration_error(pairs, bins=5):
    """Expected calibration error; None below 30 resolved pairs,
    because a number from a handful of outcomes is decoration."""
    pairs = _pairs(pairs)
    if isinstance(bins, bool) or not isinstance(bins, int) or bins < 1:
        raise ValueError("bins must be a positive int")
    if len(pairs) < 30:
        return None
    total = 0.0
    for i in range(bins):
        lo, hi = i / bins, (i + 1) / bins
        bucket = [(p, y) for p, y in pairs if lo <= p < hi or
                  (i == bins - 1 and p == 1.0)]
        if bucket:
            total += len(bucket) / len(pairs) * abs(
                sum(p for p, _ in bucket) / len(bucket) -
                sum(y for _, y in bucket) / len(bucket))
    return total


def wilson(k, n, z=1.96):
    k = _count(k, "k")
    n = _count(n, "n")
    z = _finite(z, "z")
    if z <= 0:
        raise ValueError("z must be positive")
    if k > n:
        raise ValueError("k must not exceed n")
    if n == 0:
        return (None, None)
    phat = k / n
    denom = 1 + z * z / n
    centre = (phat + z * z / (2 * n)) / denom
    half = z * math.sqrt(phat * (1 - phat) / n +
                         z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def prediction_eligibility(prediction, item, horizon_passed):
    """A prediction resolves only with a due date, a passed
    horizon, a known outcome, and no circular basis. The pilot's
    overdue-risk score uses 'overdue' as a feature, so resolving
    it against overdue outcomes would be circular and is refused.
    Returns (eligible, reasons). Degenerate shapes take the
    safest verdict: a named reason, never eligibility."""
    reasons = []
    if not isinstance(item, dict):
        item = {}
    if not isinstance(prediction, dict):
        prediction = {}
    due = item.get("due")
    if not isinstance(due, str) or not due.strip():
        reasons.append("due_missing")
    if horizon_passed is not True and not (
            type(horizon_passed) is int and horizon_passed == 1):
        reasons.append("horizon_not_passed")
    if item.get("status") not in ("done", "open"):
        reasons.append("outcome_unknown")
    basis = prediction.get("basis")
    if basis is None:
        basis_text = ""
    elif isinstance(basis, str):
        basis_text = basis
    else:
        basis_text = json.dumps(basis, ensure_ascii=False,
                                default=str, sort_keys=True)
    if "overdue" in _canon(basis_text):
        reasons.append("circular_basis_overdue")
    return (not reasons, reasons)


# --- blind suite freeze ------------------------------------------

def _cases(cases):
    if not isinstance(cases, (list, tuple)):
        raise ValueError("cases must be a list of (text, expected)")
    out = []
    for case in cases:
        if not isinstance(case, (tuple, list)) or len(case) != 2:
            raise ValueError("each case must be (text, expected)")
        out.append((case[0], case[1]))
    seen = set()
    for case in out:
        key = json.dumps(case, ensure_ascii=False, sort_keys=True,
                         default=str)
        if key in seen:
            raise ValueError("duplicate case double-counts evidence")
        seen.add(key)
    return out


def suite_hash(cases):
    canonical = json.dumps(sorted(_cases(cases), key=repr),
                           ensure_ascii=False, sort_keys=True,
                           default=str)
    return hashlib.sha256(canonical.encode()).hexdigest()


class FrozenSuite:
    """Hash-frozen before scoring; scored once. Re-scoring after
    tuning on the same cases is refused by construction: a second
    score() call raises, forcing a new suite version. Mutating
    the case list after freezing is refused at score time by
    re-checking the hash."""

    def __init__(self, name, cases):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("name must be a non-blank string")
        self.name = name
        self.cases = _cases(cases)
        self.hash = suite_hash(self.cases)
        self._scored = False

    def score(self, judge):
        if self._scored:
            raise RuntimeError(
                "suite already scored; author a new version")
        if suite_hash(self.cases) != self.hash:
            raise RuntimeError(
                "cases mutated after freeze; author a new version")
        self._scored = True
        results = [judge(text) == expected
                   for text, expected in self.cases]
        return {"name": self.name, "hash": self.hash,
                "n": len(results), "correct": sum(results),
                "accuracy": (sum(results) / len(results)
                             if results else None),
                "wilson": wilson(sum(results), len(results))}


# --- field traces --------------------------------------------------

def field_trace(dimensions_active, lateral_generated,
                lateral_survived, gates_passed, gates_total,
                evidence_added):
    """One trace record per deep answer. Yield and gate rates are
    None (unmeasured), never 0, when nothing was generated."""
    if not isinstance(dimensions_active, (list, tuple, set)):
        raise ValueError("dimensions_active must be a list of ints")
    dims = set()
    for d in dimensions_active:
        if isinstance(d, bool) or not isinstance(d, int) \
                or not 1 <= d <= 20:
            raise ValueError("dimensions are ints in 1..20")
        dims.add(d)
    lateral_generated = _count(lateral_generated, "lateral_generated")
    lateral_survived = _count(lateral_survived, "lateral_survived")
    gates_passed = _count(gates_passed, "gates_passed")
    gates_total = _count(gates_total, "gates_total")
    evidence_added = _count(evidence_added, "evidence_added")
    if lateral_survived > lateral_generated:
        raise ValueError("lateral_survived exceeds lateral_generated")
    if gates_passed > gates_total:
        raise ValueError("gates_passed exceeds gates_total")
    return {
        "dimensions_active": sorted(dims),
        "dimension_coverage": f"{len(dims)}/20",
        "lateral_generated": lateral_generated,
        "lateral_survived": lateral_survived,
        "lateral_yield": (lateral_survived / lateral_generated
                          if lateral_generated else None),
        "gate_pass_rate": (gates_passed / gates_total
                           if gates_total else None),
        "evidence_added": evidence_added,
        "empty_spin": evidence_added == 0,
    }


def proof_degree(components):
    """Component-weighted degree with weakest-link cap stated.
    components: {name: (score0_100, weight)}. Returns degree and
    the weakest component; claims cap at the weakest link."""
    if not isinstance(components, dict) or not components:
        raise ValueError("components must be a non-empty dict")
    clean = {}
    for name, pair in components.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("component names must be non-blank")
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise ValueError("each component must be (score, weight)")
        score = _finite(pair[0], "score")
        weight = _finite(pair[1], "weight")
        if not 0.0 <= score <= 100.0:
            raise ValueError("score must be in [0, 100]")
        if weight <= 0:
            raise ValueError("weight must be positive")
        clean[name] = (score, weight)
    total_w = sum(w for _, w in clean.values())
    degree = sum(s * w for s, w in clean.values()) / total_w
    weakest = min(clean, key=lambda k: clean[k][0])
    return {"degree": round(degree), "weakest": weakest,
            "weakest_score": clean[weakest][0],
            "claim_cap": clean[weakest][0]}
