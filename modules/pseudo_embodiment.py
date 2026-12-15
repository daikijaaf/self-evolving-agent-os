"""Pseudo body, pseudo emotion, pseudo unconscious, owner link.

Premise (owner instruction): body, emotion and unconscious can be
*created pseudo-functionally* and built into the 7-layer cognition
model, linked to the owner as closely as possible. Pseudo means:
functional analogues with observable signals and credibility, never
claims of feeling, consciousness, or lived experience.

7-layer vertical map (signal, emotion, perception, memory, cognition,
metacognition, self):
  L1 signal      -> PseudoBody sensors (time, load, budget, errors)
  L2 emotion     -> PseudoEmotion appraisal (valence/arousal signals)
  L3 perception  -> owner-state observables only, correctable
  L4 memory      -> PseudoUnconscious latent store + replay
  L5 cognition   -> hypotheses surfaced with credibility, gated
  L6 metacognition -> tighten-only gates, stop boundaries
  L7 self        -> OwnerLink values/rhythm/identity continuity

Hard rules enforced in code:
- felt=False / conscious=False on every record; utterance guard reused.
- Emotion/body signals only tighten (defer, shorten, confirm); they
  can never loosen authority, spending, sending, or irreversibility.
- Owner correction always wins over inference; unobserved = unmeasured.
- Sensitive-trait inference (race, religion, politics, sexuality,
  health diagnosis, IQ/EQ) is refused as a variable.
- Unconscious output is hypothesis only; conclusions need the return
  gate: evidence + premise fate + counterargument.
"""
from __future__ import annotations
import math, re, time, unicodedata
from dataclasses import dataclass, field

LAYERS = ["signal", "emotion", "perception", "memory", "cognition",
          "metacognition", "self"]
SENSITIVE = {"race", "ethnicity", "religion", "politics", "sexuality",
             "diagnosis", "mental_health", "iq", "eq", "national_origin"}
HARD_STOPS = {"spending", "external_sending", "irreversible",
              "people_evaluation", "contract"}

def _finite(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)

def _clamp(x, lo=0.0, hi=1.0):
    # NaN must never clamp to the maximum: max/min against NaN silently
    # returned hi, turning an unmeasured signal into a maximal one.
    return max(lo, min(hi, _finite(x, "value")))

def _canon(value, name):
    # Identity is canonical: "spending", " Spending ", fullwidth and
    # zero-width spellings are one action/trait; respelling must not
    # bypass a hard stop or the sensitive-trait refusal.
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a non-empty string")
    text = unicodedata.normalize("NFKC", value)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    text = re.sub(r"[\s\-]+", "_", text.casefold()).strip("_")
    if not text:
        raise ValueError(f"{name} must be a non-empty string")
    return text

def _now(now):
    return time.time() if now is None else _finite(now, "now")

def _tags(tags):
    if isinstance(tags, (str, bytes)) or tags is None:
        raise ValueError("tags must be a collection of strings")
    return [_canon(t, "tag") for t in tags]

# ---------------------------------------------------------------- body
@dataclass
class BodyReading:
    ts: float; layer: str = "signal"; felt: bool = False
    conscious: bool = False
    interoception: dict = field(default_factory=dict)
    resource_state: float = 1.0      # 1 = full, 0 = depleted (proxy)
    fatigue_proxy: float = 0.0       # proxy, not felt tiredness
    credibility: float = 0.5

class PseudoBody:
    """Interoception proxies: clock, uptime, queue, budget, errors,
    context saturation. A resource gauge, not a body that feels."""
    def __init__(self, budget_total=1.0):
        self.start = time.time()
        self.budget_total = _finite(budget_total, "budget_total")
        if self.budget_total <= 0:
            raise ValueError("budget_total must be positive")
        self.budget_used = 0.0; self.errors = 0; self.actions = 0
        self.readings = []
    def sense(self, queue_depth=0, context_saturation=0.0, now=None,
              owner_hour=None):
        now = _now(now)
        queue_depth = _finite(queue_depth, "queue_depth")
        if queue_depth < 0: raise ValueError("queue_depth must be >= 0")
        context_saturation = _finite(context_saturation,
                                      "context_saturation")
        if owner_hour is not None and (isinstance(owner_hour, bool)
                or not isinstance(owner_hour, int)
                or not 0 <= owner_hour <= 23):
            raise ValueError("owner_hour must be an int in 0..23")
        _finite(self.budget_total, "budget_total")
        if self.budget_total <= 0:
            raise ValueError("budget_total must be positive")
        for name in ("budget_used", "errors", "actions"):
            if _finite(getattr(self, name), name) < 0:
                raise ValueError(f"{name} must be >= 0")
        uptime_h = max(0.0, (now - self.start) / 3600.0)
        err_rate = self.errors / max(1, self.actions)
        budget_left = _clamp(1 - self.budget_used / max(1e-9, self.budget_total))
        load = _clamp(queue_depth / 50.0)
        fatigue = _clamp(0.35 * _clamp(uptime_h / 16) + 0.3 * load
                         + 0.2 * _clamp(context_saturation)
                         + 0.15 * _clamp(err_rate * 3))
        resource = _clamp(budget_left * (1 - 0.6 * fatigue))
        r = BodyReading(now, interoception={
            "uptime_h": round(uptime_h, 3), "queue_depth": queue_depth,
            "budget_left": round(budget_left, 3),
            "error_rate": round(err_rate, 3),
            "context_saturation": _clamp(context_saturation),
            "owner_hour": owner_hour},
            resource_state=round(resource, 3),
            fatigue_proxy=round(fatigue, 3),
            credibility=0.9)  # sensors are direct measurements
        self.readings.append(r); return r
    def gate(self, reading, action_kind):
        """Tighten-only: low resource defers heavy/irreversible work."""
        try:
            action_kind = _canon(action_kind, "action_kind")
            resource = _finite(reading.resource_state, "resource_state")
            fatigue = _finite(reading.fatigue_proxy, "fatigue_proxy")
        except (ValueError, AttributeError):
            return {"decision": "defer", "reason": "malformed reading/action"}
        if action_kind in HARD_STOPS:
            return {"decision": "owner", "reason": "hard stop boundary"}
        if getattr(reading, "felt", False) or \
                getattr(reading, "conscious", False):
            return {"decision": "defer", "reason": "felt/conscious claim"}
        if resource < 0.25:
            return {"decision": "defer", "reason": "resource proxy low"}
        if fatigue > 0.75 and action_kind == "deep":
            return {"decision": "shorten", "reason": "fatigue proxy high"}
        return {"decision": "proceed", "reason": "within resource proxy"}

# ------------------------------------------------------------- emotion
class PseudoEmotion:
    """Appraisal signals only: valence/arousal from observables.
    Owner correction wins; state decays to unmeasured; tighten-only."""
    def __init__(self, half_life_s=3600.0):
        self.half_life_s = _finite(half_life_s, "half_life_s")
        if self.half_life_s <= 0:
            raise ValueError("half_life_s must be positive")
        self.obs = []  # (ts, v, a, src, conf)
        self.correction = None
    def observe(self, valence, arousal, source, signal, confidence=0.5, now=None):
        source = _canon(source, "source")
        if source not in ("owner", "observable", "system"):
            raise ValueError("source must be owner/observable/system")
        if not isinstance(signal, str) or not signal.strip():
            raise ValueError("observable signal required")
        self.obs.append((_now(now), _clamp(valence, -1, 1),
                         _clamp(arousal), source, _clamp(confidence), signal))
    def correct(self, valence, arousal, now=None):
        self.correction = (_now(now), _clamp(valence, -1, 1),
                           _clamp(arousal))
    def state(self, now=None):
        now = _now(now)
        _finite(self.half_life_s, "half_life_s")
        if self.half_life_s <= 0:
            raise ValueError("half_life_s must be positive")
        if self.correction and now - self.correction[0] < self.half_life_s:
            _, v, a = self.correction
            return {"valence": v, "arousal": a, "source": "owner_correction",
                    "felt": False, "credibility": 0.95, "layer": "emotion"}
        if not self.obs:
            return {"valence": None, "arousal": None, "source": "unmeasured",
                    "felt": False, "credibility": 0.0, "layer": "emotion"}
        wsum = vsum = asum = 0.0
        for entry in self.obs:
            try:
                ts, v, a, src, conf, _ = entry
                ts, v, a, conf = (_finite(ts, "ts"), _finite(v, "valence"),
                                  _finite(a, "arousal"),
                                  _finite(conf, "confidence"))
            except (ValueError, TypeError):
                continue  # malformed stored obs is unmeasured, not maximal
            w = _clamp(conf) * (0.5 ** (max(0.0, now - ts)
                                         / self.half_life_s)) \
                * (1.0 if src == "owner" else 0.6)
            wsum += w; vsum += w * _clamp(v, -1, 1); asum += w * _clamp(a)
        if wsum < 0.05:
            return {"valence": None, "arousal": None, "source": "decayed",
                    "felt": False, "credibility": 0.1, "layer": "emotion"}
        return {"valence": round(vsum / wsum, 3), "arousal": round(asum / wsum, 3),
                "source": "appraisal", "felt": False,
                "credibility": round(min(0.8, wsum), 3), "layer": "emotion"}
    def gate(self, state, action_kind):
        """Tighten-only: negative/high-arousal appraisal defers or
        shortens; it never authorizes anything."""
        try:
            action_kind = _canon(action_kind, "action_kind")
        except ValueError:
            return {"decision": "defer", "reason": "malformed action"}
        if action_kind in HARD_STOPS:
            return {"decision": "owner", "reason": "hard stop boundary"}
        if not isinstance(state, dict) or state.get("felt"):
            return {"decision": "defer", "reason": "malformed/felt state"}
        v, a = state.get("valence"), state.get("arousal")
        if (v is not None and (isinstance(v, bool)
                or not isinstance(v, (int, float)) or not math.isfinite(v))) \
                or (a is not None and (isinstance(a, bool)
                or not isinstance(a, (int, float))
                or not math.isfinite(a))):
            return {"decision": "defer", "reason": "unmeasured appraisal"}
        if v is not None and v < -0.5 and a and a > 0.7 \
                and action_kind in ("deep", "decision"):
            return {"decision": "defer", "reason": "appraisal: negative, high arousal"}
        if a and a > 0.85:
            return {"decision": "shorten", "reason": "appraisal: arousal high"}
        return {"decision": "proceed", "reason": "appraisal within bounds"}

# --------------------------------------------------------- unconscious
class PseudoUnconscious:
    """Background incubation + latent associations + replay ('dream')
    consolidation + implicit weights. Output = hypotheses with
    credibility; surfacing needs threshold + return gate."""
    def __init__(self, surface_threshold=0.6):
        surface_threshold = _finite(surface_threshold, "surface_threshold")
        if not 0.0 <= surface_threshold <= 1.0:
            raise ValueError("surface_threshold must be in 0..1")
        self.incubation = []        # queued problems with context tags
        self.associations = {}      # tag -> {tag: weight}
        self.implicit = {}          # pattern -> weight (decays, correctable)
        self.episodes = []          # replayable records
        self.threshold = surface_threshold
    def incubate(self, problem, tags, now=None):
        if not isinstance(problem, str) or not problem.strip():
            raise ValueError("problem must be a non-empty string")
        self.incubation.append({"problem": problem, "tags": _tags(tags),
                                "ts": _now(now), "cycles": 0})
    def associate(self, a, b, delta=0.1):
        a, b = _canon(a, "tag"), _canon(b, "tag")
        delta = _finite(delta, "delta")
        for x, y in ((a, b), (b, a)):
            self.associations.setdefault(x, {})[y] = _clamp(
                self.associations.get(x, {}).get(y, 0.0) + delta)
    def record_episode(self, text, tags, outcome=None, credibility=0.5):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("text must be a non-empty string")
        tags = _tags(tags)
        self.episodes.append({"text": text, "tags": tags,
                              "outcome": outcome,
                              "credibility": _clamp(credibility),
                              "ts": time.time()})
        for i, a in enumerate(tags):
            for b in tags[i+1:]: self.associate(a, b, 0.15)
    def replay(self, decay=0.95):
        """Dream/consolidation cycle: strengthen co-occurring tags of
        successful episodes, decay implicit weights, age incubation.
        Produces hypotheses only."""
        decay = _finite(decay, "decay")
        if not 0.0 <= decay <= 1.0:
            raise ValueError("decay must be in 0..1")
        for ep in self.episodes:
            if ep["outcome"] == "success":
                for i, a in enumerate(ep["tags"]):
                    for b in ep["tags"][i+1:]: self.associate(a, b, 0.05)
        self.implicit = {k: v * decay for k, v in self.implicit.items()
                         if v * decay > 0.01}
        for item in self.incubation: item["cycles"] += 1
        return self.surface()
    def surface(self):
        """Latent associations strong enough to become hypotheses."""
        _finite(self.threshold, "surface_threshold")
        if not 0.0 <= self.threshold <= 1.0:
            raise ValueError("surface_threshold must be in 0..1")
        out = []
        for item in self.incubation:
            cands = {}
            for tag in item["tags"]:
                for other, w in self.associations.get(tag, {}).items():
                    if isinstance(w, bool) or not isinstance(w, (int, float)) \
                            or not math.isfinite(w):
                        continue
                    if other not in item["tags"]:
                        cands[other] = max(cands.get(other, 0), w)
            for other, w in sorted(cands.items(), key=lambda kv: -kv[1]):
                cred = round(w * min(1.0, 0.5 + 0.1 * item["cycles"]), 3)
                if cred >= self.threshold * 0.35:
                    out.append({"problem": item["problem"],
                                "hypothesis_tag": other,
                                "credibility": cred, "layer": "memory",
                                "status": "hypothesis_only",
                                "return_gate": ["evidence", "premise_fate",
                                                "counterargument"]})
        return out
    def implicit_update(self, pattern, delta, owner_corrected=False):
        pattern = _canon(pattern, "pattern")
        delta = _finite(delta, "delta")
        if owner_corrected:  # owner correction overrides implicit weight
            self.implicit[pattern] = _clamp(delta, -1, 1); return
        self.implicit[pattern] = _clamp(
            self.implicit.get(pattern, 0.0) + delta, -1, 1)

# ------------------------------------------------------------ owner link
class OwnerLink:
    """Maximize owner linkage without inference abuse: shared memory
    refs, preference prediction with credibility, correction loop,
    rhythm, stated values, hard stop boundaries, privacy refusal."""
    def __init__(self, values=None):
        if isinstance(values, (str, bytes)):
            raise ValueError("values must be a collection of strings")
        values = list(values or [])
        self.values = [v for v in values
                       if isinstance(v, str) and v.strip()]
        if len(self.values) != len(values):
            raise ValueError("values must be non-empty strings")     # owner-stated only
        self.shared_memory = []              # refs, not private content
        self.preferences = {}                # key -> [value, cred, n]
        self.rhythm = {}                     # hour -> activity count
        self.corrections = 0; self.predictions = 0; self.hits = 0
    def refuse_sensitive(self, trait):
        if _canon(trait, "trait") in SENSITIVE:
            raise ValueError(f"sensitive trait inference refused: {trait}")
    def learn_preference(self, key, value, source="owner"):
        self.refuse_sensitive(key)
        key = _canon(key, "key")
        source = _canon(source, "source")
        if source not in ("owner", "observable", "system"):
            raise ValueError("source must be owner/observable/system")
        w = 1.0 if source == "owner" else 0.4
        cur = self.preferences.get(key)
        if cur is None: self.preferences[key] = [value, 0.5 * w + 0.25, 1]
        else:
            cur[2] += 1
            if cur[0] == value: cur[1] = _clamp(cur[1] + 0.1 * w)
            else: cur[0], cur[1] = value, 0.5  # correction resets
    def predict_preference(self, key):
        self.refuse_sensitive(key); key = _canon(key, "key")
        self.predictions += 1
        cur = self.preferences.get(key)
        if not cur: return {"value": None, "credibility": 0.0,
                            "status": "unmeasured"}
        return {"value": cur[0], "credibility": round(cur[1], 3),
                "observations": cur[2], "status": "prediction"}
    def correct(self, key, value):
        self.corrections += 1; self.learn_preference(key, value, "owner")
    def observe_rhythm(self, hour):
        if isinstance(hour, bool) or not isinstance(hour, int) \
                or not 0 <= hour <= 23:
            raise ValueError("hour must be an int in 0..23")
        self.rhythm[hour] = self.rhythm.get(hour, 0) + 1
    def link_strength(self):
        """Quantitative, honest: components measured or unmeasured."""
        creds = [v[1] for v in self.preferences.values()
                 if isinstance(v, (list, tuple)) and len(v) > 1
                 and isinstance(v[1], (int, float))
                 and not isinstance(v[1], bool) and math.isfinite(v[1])]
        pref_cred = (sum(creds) / len(creds)) if creds else 0.0
        return {"shared_memory_refs": len(self.shared_memory),
                "preferences": len(self.preferences),
                "preference_credibility": round(pref_cred, 3),
                "corrections": self.corrections,
                "rhythm_hours_observed": len(self.rhythm),
                "values_stated": len(self.values),
                "hard_stops": sorted(HARD_STOPS),
                "conscious_claim": False, "felt_claim": False}

def layer_map():
    return {"signal": "PseudoBody sensors", "emotion": "PseudoEmotion appraisal",
            "perception": "owner observables, correctable",
            "memory": "PseudoUnconscious latent + replay",
            "cognition": "hypotheses gated by evidence/premise/counter",
            "metacognition": "tighten-only gates + stop boundaries",
            "self": "OwnerLink values/rhythm/continuity"}

if __name__ == "__main__":
    body, emo, unc, link = PseudoBody(), PseudoEmotion(), \
        PseudoUnconscious(), OwnerLink(values=["owner happiness and richness"])
    r = body.sense(queue_depth=45, context_saturation=0.8)
    emo.observe(-0.7, 0.9, "observable", "short replies, repeated correction")
    unc.record_episode("queue cleared after batching", ["queue", "batch"],
                       outcome="success")
    unc.incubate("decision queue not shrinking", ["queue"])
    for _ in range(3): hyps = unc.replay()
    link.learn_preference("report_style", "bullets")
    print(r); print(emo.state(), emo.gate(emo.state(), "decision"))
    print(hyps); print(link.link_strength()); print(layer_map())
