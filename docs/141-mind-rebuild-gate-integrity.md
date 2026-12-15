# 141 Mind-rebuild gate integrity (v1.144.0)

Constant: user P00 (a conclusion-eligible blank claim spends
owner trust; stale degree numbers re-mint replaced scores).
Proof hole: self-dialogue / layer-reading gate validity in
modules/mind_rebuild.py, different parent from language
tripwire (docs/140); observer.dialogue_gate and
soul_evolution pass-rate wrap this gate. Measurement:
adversarial shape probes. Falsifier: any blank/malformed
probe still conclusion-eligible, a registry mutation sticks,
degrees re-mint vessel 92 / external 71, or a normal-shape
verdict changes.

## Premise attack (measured 2026-12-15 13:29 JST cycle)

Premises attacked: (1) Non-empty means stated — fallen:
claim/evidence/counterargument/owner_value of whitespace
(or claim None) passed with claim_strength_cap 0.31.
(2) Present means measured — fallen: credibility=True and
cost_risk_time {cost: NaN, risk: -1, time_estimate: True}
passed; credibility="high" and
cost_risk_time="x" crashed instead of weakening, losing a
pass-rate summary. (3) Registries fixed — fallen: setting
CORPUS credibility to 1.0 rewrote later layer readings,
layer_reading returned the LAYER_SOURCES list by reference
(appendable), rebuild_plan returned CORPUS by reference
(settable to 0.0). (4) Degree numbers current — fallen:
degrees() returned vessel 92, external 71, set 64 after the
held correction to vessel 90 / external capability 20-40
(71 an old design score). Counterexample kept: normal
dialogue, layer reading and plan shapes unchanged.
Descriptive risk/time ("low"/"1m", established caller
shape) survives as stated estimate. Semantic quality
undecided: stated evidence is not true evidence; field
pass rate unmeasured. Competition: raise
vs missing for malformed dialogue; missing won (gate
weakens to hypothesis, summary survives), raise kept for
layer_reading (existing contract).

## Fix

Non-blank-text and finite non-bool numeric guards; blank
claim named missing; malformed credibility/cost-risk-time
read missing, never crash; layer_reading refuses blank
evidence, bool/NaN value, non-text sublayer; CORPUS /
LAYER_SOURCES / HORIZONTAL_SOURCES / PREMISE_FATES are
read-only (nested too), plan and reading return copies;
degrees() vessel 90, external "20-40", no composite set.
Backtest: callers observer.dialogue_gate and
soul_evolution pass-rate use normal shapes, unchanged.

## Fate

Inventory increment 0 observed; inventory unit still
constructed, owner confirmation pending; accumulation
unmeasured. Owner minutes 0, no queue. Degrees held soul 81 /
vessel 90 / proof 31. Update, not Evolution: no unknown-task
improvement measured.
