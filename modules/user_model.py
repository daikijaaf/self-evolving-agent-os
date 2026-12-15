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
import math, time, unicodedata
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
})


def _canon(text):
    """Canonical identity: NFKC, format-char strip, casefold, space-fold."""
    if not isinstance(text, str):
        raise ValueError("identifier must be a string")
    t = unicodedata.normalize("NFKC", text)
    t = "".join(c for c in t if unicodedata.category(c) != "Cf")
    t = "_".join(t.strip().casefold().split())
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


class UserModel:
    """Per-user attributes x confidence x window x layer."""

    def __init__(self, threshold=STATEMENT_THRESHOLD):
        self.threshold = _finite_unit(threshold, "threshold")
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
        if attr in _SENSITIVE:
            raise ValueError(f"sensitive attribute refused: {attr}")
        if window not in WINDOWS:
            raise ValueError(f"unknown window: {window!r}")
        if layer not in LAYERS:
            raise ValueError(f"unknown layer: {layer!r}")
        if value is None or (isinstance(value, str) and not value.strip()):
            raise ValueError("value must not be blank")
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
            return dict(old)
        rec = {"user": key[0], "attribute": attr, "value": value,
               "confidence": conf, "window": window, "layer": layer,
               "source": source, "note": note, "ts": float(ts),
               "evidence": (old["evidence"] + 1) if old else 1}
        self._attrs[key] = rec
        return dict(rec)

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
        now = time.time() if now is None else now
        u = self._user(user)
        stated, withheld = {}, []
        for (uu, attr, w), rec in sorted(self._attrs.items()):
            if uu != u or w != window:
                continue
            conf = self._decayed(rec, now)
            if conf >= self.threshold:
                stated[attr] = {"value": rec["value"],
                                "confidence": round(conf, 4),
                                "layer": rec["layer"], "source": rec["source"],
                                "evidence": rec["evidence"]}
            else:
                withheld.append(attr)  # name only: value never stated
        return {"user": u, "window": window, "stated": stated,
                "below_threshold": withheld}

    def effective(self, user, attribute, *, now=None):
        """Session beats event beats yearly, each only if above threshold."""
        now = time.time() if now is None else now
        u, attr = self._user(user), _canon(attribute)
        for window in ("session", "event", "yearly"):
            rec = self._attrs.get((u, attr, window))
            if rec and self._decayed(rec, now) >= self.threshold:
                return {"value": rec["value"], "window": window,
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
        u = _canon(user)
        counts = {}
        for t in self._traces:
            if t.user != u:
                continue
            for why in set(t.whys):
                counts[why] = counts.get(why, 0) + 1
        return [{"why": w, "support": n} for w, n in
                sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
                if n >= min_support]


class ContextGraph:
    """Cross-user associations over stated attributes, support-gated."""

    def __init__(self, model, min_support=MIN_GRAPH_SUPPORT):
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
