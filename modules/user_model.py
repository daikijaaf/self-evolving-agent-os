"""User model with confidence, time context, and a context graph. Stdlib only.

Prototype of the commerce user-model approach (attributes with confidence,
yearly/event/session time windows, four layers, decision trace -> user
intelligence -> context graph) applied to this OS's owner model.

    from user_model import UserModel, DecisionTrace, ContextGraph
    m = UserModel()
    m.observe("u1", "price_band", "6000-9000", confidence=0.92,
              window="yearly", layer="user_features", source="behaviour")
    m.observe("u1", "price_band", "28000-48000", confidence=0.8,
              window="event", layer="memory_profile", source="owner",
              note="wedding in June")
    m.state("u1", "yearly")   # long-run band unchanged by the event week
    m.effective("u1", "price_band")  # event window wins while it lasts

Hard rules (enforced in code):
- Every attribute carries a confidence in [0, 1]. Below the statement
  threshold the model withholds the value: it never states what it cannot
  support. Unobserved attributes are "unmeasured", never defaulted.
- Time windows are separate records. An event-week or session observation
  never overwrites the yearly (long-run) record, so a week of premium
  browsing is not read as a rise in income.
- Confidence decays with age, fastest for session, slowest for yearly.
- Owner correction wins over system inference in the same window.
- Sensitive attributes (race, religion, health, politics, ...) are refused.
- Cross-user associations are stated only with distinct-user support at or
  above a floor, and are labelled candidates, never laws.
"""
from __future__ import annotations
import copy, math, re, time, unicodedata
from types import MappingProxyType

LAYERS = ("raw_signal", "identity", "user_features", "memory_profile")
WINDOWS = ("yearly", "event", "session")
# confidence half-life in seconds per window
HALF_LIFE = MappingProxyType({"yearly": 365 * 86400.0,
                              "event": 14 * 86400.0,
                              "session": 3600.0})
STATEMENT_THRESHOLD = 0.5
MIN_GRAPH_SUPPORT = 3

_SENSITIVE = frozenset({
    "race", "ethnicity", "religion", "religious_belief", "health",
    "disability", "mental_health", "political_opinion", "sexual_orientation",
    "sex_life", "criminal_history", "union_membership", "national_origin",
    "political_opinions", "religious_beliefs",
})


def _canon(text):
    """Canonical identity: NFKC, format-char strip, casefold, space-fold."""
    if not isinstance(text, str):
        raise ValueError("identifier must be a string")
    t = unicodedata.normalize("NFKC", text)
    t = "".join(c for c in t if unicodedata.category(c) != "Cf")
    # Separator spelling is not identity: "mental-health",
    # "mental health" and "mental_health" are one attribute, so a
    # hyphen cannot walk a sensitive attribute past the refusal.
    t = re.sub(r"[\s\-/]+", "_", t.strip().casefold())
    t = re.sub(r"_+", "_", t).strip("_")
    if not t:
        raise ValueError("identifier must not be blank")
    return t


def _finite_unit(x, name):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise ValueError(f"{name} must be a number")
    x = float(x)
    if not math.isfinite(x) or not 0.0 <= x <= 1.0:
        raise ValueError(f"{name} must be finite and within [0, 1]")
    return x


def _is_sensitive(attr):
    """Sensitive as a whole segment: health_status, user_health and
    mental_health_score are refused; healthcare_spending (segment
    "healthcare") is not. Substring matching would over-refuse."""
    return any(attr == s or attr.startswith(s + "_")
               or attr.endswith("_" + s) or ("_" + s + "_") in attr
               for s in _SENSITIVE)


def _valid_value(value):
    if value is None:
        raise ValueError("value must not be blank")
    if isinstance(value, str):
        visible = "".join(c for c in unicodedata.normalize("NFKC", value)
                          if unicodedata.category(c) != "Cf")
        if not visible.strip():
            raise ValueError("value must not be blank/invisible")
    elif isinstance(value, float) and not math.isfinite(value):
        raise ValueError("value must be finite")
    elif isinstance(value, (list, tuple, dict, set, frozenset)) and not value:
        raise ValueError("value must not be an empty container")
    return copy.deepcopy(value)


def _valid_now(now):
    if now is None:
        return time.time()
    if isinstance(now, bool) or not isinstance(now, (int, float)) \
            or not math.isfinite(float(now)):
        raise ValueError("now must be a finite timestamp")
    return float(now)


def _valid_threshold(value):
    # Threshold 0 states everything, including confidence-0 records:
    # the withhold-below-threshold rule would be switched off.
    v = _finite_unit(value, "threshold")
    if v <= 0.0:
        raise ValueError("threshold must be in (0, 1]")
    return v


class UserModel:
    """Per-user attributes x confidence x window x layer."""

    def __init__(self, threshold=STATEMENT_THRESHOLD):
        self.threshold = _valid_threshold(threshold)
        self._attrs = {}    # (user, attr, window) -> record dict
        self._aliases = {}  # canonical alias -> canonical user

    # identity layer: one person, across every screen
    def link_identity(self, user, alias):
        self._aliases[_canon(alias)] = _canon(user)

    def _user(self, user):
        u = _canon(user)
        seen = set()
        while u in self._aliases and u not in seen:
            seen.add(u)
            u = self._aliases[u]
        return u

    def observe(self, user, attribute, value, *, confidence, window="yearly",
                layer="user_features", source="system", note="", ts=None):
        attr = _canon(attribute)
        if _is_sensitive(attr):
            raise ValueError(f"sensitive attribute refused: {attr}")
        if window not in WINDOWS:
            raise ValueError(f"unknown window: {window!r}")
        if layer not in LAYERS:
            raise ValueError(f"unknown layer: {layer!r}")
        value = _valid_value(value)
        # Source identity canonicalizes: "owner " / "Owner" is the
        # owner, so respelling cannot demote an owner record to a
        # system-overwritable one (or promote a system record).
        source = _canon(source)
        if not isinstance(note, str):
            raise ValueError("note must be a string")
        conf = _finite_unit(confidence, "confidence")
        now = time.time()
        ts = now if ts is None else ts
        if isinstance(ts, bool) or not isinstance(ts, (int, float)) \
                or not math.isfinite(float(ts)) or float(ts) > now:
            raise ValueError("ts must be a finite past timestamp")
        key = (self._user(user), attr, window)
        old = self._attrs.get(key)
        # owner correction wins over system inference in the same window
        if old and old["source"] == "owner" and source != "owner":
            return copy.deepcopy(old)
        rec = {"user": key[0], "attribute": attr, "value": value,
               "confidence": conf, "window": window, "layer": layer,
               "source": source, "note": note, "ts": float(ts),
               "evidence": (old["evidence"] + 1) if old else 1}
        self._attrs[key] = rec
        return copy.deepcopy(rec)

    def correct(self, user, attribute, value, *, window="yearly", note=""):
        return self.observe(user, attribute, value, confidence=1.0,
                            window=window, layer="memory_profile",
                            source="owner", note=note)

    def _decayed(self, rec, now):
        age = max(0.0, now - rec["ts"])
        return rec["confidence"] * 0.5 ** (age / HALF_LIFE[rec["window"]])

    def state(self, user, window="yearly", *, now=None):
        """Stated attributes for one window; below-threshold values withheld."""
        if window not in WINDOWS:
            raise ValueError(f"unknown window: {window!r}")
        now = _valid_now(now)
        threshold = _valid_threshold(self.threshold)
        u = self._user(user)
        stated, withheld = {}, []
        for (uu, attr, w), rec in sorted(self._attrs.items()):
            if uu != u or w != window:
                continue
            conf = self._decayed(rec, now)
            if conf >= threshold:
                stated[attr] = {"value": copy.deepcopy(rec["value"]),
                                "confidence": round(conf, 4),
                                "layer": rec["layer"], "source": rec["source"],
                                "evidence": rec["evidence"]}
            else:
                withheld.append(attr)  # name only: value never stated
        return {"user": u, "window": window, "stated": stated,
                "below_threshold": withheld}

    def effective(self, user, attribute, *, now=None):
        """Session beats event beats yearly, each only if above threshold."""
        now = _valid_now(now)
        threshold = _valid_threshold(self.threshold)
        u, attr = self._user(user), _canon(attribute)
        for window in ("session", "event", "yearly"):
            rec = self._attrs.get((u, attr, window))
            if rec and self._decayed(rec, now) >= threshold:
                return {"value": copy.deepcopy(rec["value"]), "window": window,
                        "confidence": round(self._decayed(rec, now), 4),
                        "note": rec["note"]}
        return {"value": None, "window": None, "confidence": 0.0,
                "status": "unmeasured"}

    def coverage(self, user):
        u = self._user(user)
        attrs = {a for (uu, a, _w) in self._attrs if uu == u}
        return {"user": u, "attributes": len(attrs),
                "records": sum(1 for (uu, _a, _w) in self._attrs if uu == u)}


class DecisionTrace:
    """A connected sequence of WHYs leading to one transaction."""

    def __init__(self, user, whys, transaction):
        if not isinstance(whys, (list, tuple)) or not whys:
            raise ValueError("a trace needs at least one WHY")
        steps = []
        for w in whys:
            if not isinstance(w, str) or not w.strip():
                raise ValueError("every WHY must be non-blank text")
            steps.append(w.strip())
        if not isinstance(transaction, str) or not transaction.strip():
            raise ValueError("transaction must be non-blank text")
        self.user = _canon(user)
        self.whys = tuple(steps)
        self.transaction = transaction.strip()


class UserIntelligence:
    """Decision patterns across one user's traces, with support counts."""

    def __init__(self):
        self._traces = []

    def add(self, trace):
        if not isinstance(trace, DecisionTrace):
            raise ValueError("expected DecisionTrace")
        self._traces.append(trace)

    def patterns(self, user, *, min_support=2):
        if isinstance(min_support, bool) or not isinstance(min_support, int) \
                or min_support < 2:
            raise ValueError("min_support must be an int >= 2")
        u = _canon(user)
        counts, display = {}, {}
        seen = set()
        for t in self._traces:
            if t.user != u:
                continue
            # The same trace added twice is one observation, not
            # support 2; WHY identity canonicalizes across spelling.
            identity = (tuple(_canon(w) for w in t.whys),
                        _canon(t.transaction))
            if identity in seen:
                continue
            seen.add(identity)
            for why in {_canon(w): w for w in t.whys}.values():
                key = _canon(why)
                if key not in display:
                    display[key] = why
                counts[key] = counts.get(key, 0) + 1
        return [{"why": display[w], "support": n} for w, n in
                sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
                if n >= min_support]


class ContextGraph:
    """Cross-user associations over stated attributes, support-gated."""

    def __init__(self, model, min_support=MIN_GRAPH_SUPPORT):
        if not isinstance(model, UserModel):
            raise ValueError("model must be a UserModel")
        if isinstance(min_support, bool) or not isinstance(min_support, int) \
                or min_support < 2:
            raise ValueError("min_support must be an int >= 2")
        self.model = model
        self.min_support = min_support

    def associations(self, window="yearly", *, now=None):
        """Attribute=value pairs co-stated for the same users.

        Returns candidates with distinct-user support; pairs below the
        support floor are withheld entirely, never stated as patterns.
        """
        if window not in WINDOWS:
            raise ValueError(f"unknown window: {window!r}")
        if isinstance(self.min_support, bool) \
                or not isinstance(self.min_support, int) \
                or self.min_support < 2:
            raise ValueError("min_support must be an int >= 2")
        by_user = {}
        for (u, _a, w) in list(self.model._attrs):
            if w == window:
                by_user.setdefault(u, None)
        pair_users = {}
        for u in by_user:
            stated = self.model.state(u, window, now=now)["stated"]
            items = sorted((a, repr(v["value"])) for a, v in stated.items())
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    pair_users.setdefault((items[i], items[j]), set()).add(u)
        out = []
        for (a, b), users in sorted(pair_users.items()):
            if len(users) >= self.min_support:
                out.append({"pair": [list(a), list(b)],
                            "support_users": len(users),
                            "status": "candidate"})  # never a "law"
        return out
