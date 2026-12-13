# Credibility integrity (v1.117.0)

Cycle accounting: constant user (P00), via the proof gate on the
central credibility score every other quantity derives from
(docs/26). Proof hole named: validity of modules/credibility.py,
whose decision_gate is documented tighten-only ("credibility can
only tighten a decision gate, never expand authority").
Inventory units added: 0. Owner minutes requested: 0 (no queue
addition). Degrees held: soul 81, vessel 90, proof 31. Update,
not Evolution; gate hardening is not phase-one progress
(docs/87/88). No consultation with another AI this cycle.

## Measured before

Run directly against the module: _clamp turned NaN into 1.0
(min(1.0, nan) == 1.0 in Python), so a failed measurement read as
maximum credibility everywhere: band(NaN) = "established",
forgetting_state(NaN) = "active", decision_gate(NaN) routed
"proxy" at credibility 1.0, cost_tier_selection(NaN) picked the
cheapest credibility tier, prediction_confidence(0.9, NaN)
returned the stated 0.9 unshrunk with a zero-width interval, and
derived_credibility([NaN]) = 0.95. decision_gate(True) also
routed proxy. Source(alpha=inf) gave trust NaN, which then
clamped to maximum in the source term; record_outcome weight=inf
did the same. Independence identity was spelling-keyed:
corroborations from "Wire", "wire " and "WIRE" counted as 3
independent groups (score 0.911 vs 0.764 for one), and the origin
corroborated itself under a respelled key. Item(synthetic="no")
was truthy-capped; half_life_days=NaN passed validation;
decision_threshold with reversibility=NaN silently raised the
threshold to 0.75 instead of refusing the unmeasured input.

Falsifier pre-registered: any unmeasured shape still claiming a
score, band, tier or proxy route, or respelled origins still
counting independently, means rollback.

## Dialectic and premise attack

- Thesis: callers pass measured scores in [0,1]; clamping is a
  convenience for slight overshoot. Antithesis: NaN is exactly
  what a failed upstream measurement produces, and the clamp
  converted it into the strongest possible claim, inverting the
  tighten-only gate. Synthesis: finite overshoot still clamps
  (documented caps rely on it); non-finite, bool and non-numeric
  refuse. Unmeasured is not zero and not one (docs/91).
- Premise: independence_key is caller-assigned identity, exact
  spelling is the contract. Attack: the same respelling hole fell
  in inventory (docs/109), observer (docs/110), holdout (docs/111),
  adoption (docs/112) and proxy labels (docs/113); one wire story
  under three spellings manufactured independent corroboration.
  Fate: fallen; identity canonicalizes strip+casefold. Alias keys
  ("wire-a" vs "ap-wire" for one origin) still evade, undecided.
- Premise: refusing invalid input breaks adapters that feed stored
  rows (label_state, thought_from_row, memory_view). Attack
  measured: no caller outside tests in-repo; stored NaN confidence
  previously became credibility 1.0, which is worse than a loud
  refusal at load. Fate: survived for in-repo use; a loader that
  meets NaN rows must now decide explicitly, recorded here.
- Premise: this makes credibility trustworthy. Fate: fallen.
  Priors and half-lives remain policy knobs, independence is only
  as good as the assigned key, and caller-asserted provenance is
  still believed. Calibration against logged outcomes remains
  unmeasured; proof 31 held.

## Competition

Three candidate fixes: (1) map NaN to 0 in _clamp, (2) validate at
every caller/adapter, (3) refuse non-finite/bool inside the module
at the clamp and constructors. (1) fell: silently converting
unmeasured to zero contradicts docs/91 and hides failed
measurements as refuted ones. (2) fell: no production caller
enforces it, and the adapters are the callers. (3) won: smallest
change, normal paths and finite clamping unchanged.

## Implemented

_finite guard under _clamp and every constructor/entry point
(Source alpha/beta, record_outcome weight, Corroboration stance/
strength, Outcome/Correction, Item asserted/importance/
derivation_trust/half-life/timestamps, synthetic/pinned exactly
bool, prediction stated_p/base_rate, complexity, retrieval
weights); kind and independence_key canonicalize strip+casefold.
All measured shapes above now refuse or count once; existing
tests unchanged and passing (446 module tests, +1 regression
test). Backtest: credibility has no caller outside its tests
in-repo, so no recorded score changes; labeled thought data is
the shape table above.
