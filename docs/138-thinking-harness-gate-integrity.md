# 138 Thinking-harness gate integrity (v1.141.0)

Constant: user P00 (a thinking gate that passes blank evidence
spends owner trust and owner time re-checking by hand). Proof
hole: thinking-harness verdict validity, different parent from
premise gate (docs/137). Measurement: adversarial shape probes
against modules/thinking_harness.py. Falsifier: any probe still
passes/claims, or a normal-shape verdict changes.

## Premise attack (measured 2026-12-15 10:29 JST cycle)

Premises attacked: (1) Present fields are evidence — fallen:
verify_lateral and transition_gate accepted whitespace-only
evidence/counterargument as conclusion-eligible, and
cost_risk_time {cost:"no", risk:NaN, time_estimate:-5} passed
the full gate; bool credibility passed. (2) Failed measurement
reads as caution — fallen: NaN credibility/uncertainty made
lateral_trigger return False (no sideways jump, the trap the
trigger exists to break), unanimous="no" returned the string
"no", weave_plan budget was NaN or negative minutes.
(3) Empty spin stops spinning — fallen: new_evidence="no" is
truthy, so empty_spin never fired. (4) Coverage measures the
frame — fallen: invented layers/moves reported 20/7 and
20/14, gate_passed="no" counted 20/20. Counterexample kept:
recorded int 1/0 evidence shapes and normal verdicts
unchanged. Paraphrase/semantic quality of evidence survives
undecided: gates check presence and shape, not truth.

## Fix

One canonical identity (NFKC + format-strip + casefold +
separator normalization) for depth/kind/premise fate/coverage
names; blank evidence/counterargument/premise_named refused;
credibility/uncertainty/risk/impact finite in [0,1], budget
finite > 0, counts non-negative int, unanimous exact bool
(raise, loud); unknown transition kind blocks (safest verdict);
cost_risk_time fields finite non-bool >= 0; evidence counts
only as True/1; coverage counts only named layers/moves/
procedures and gate_passed exactly True. Normal shapes
unchanged (531 module tests pass, unittest, incl. untracked
somatic test). Backtest: callers are tests plus
dimension_frame traverse_plan_2x with normal shapes.

## Fate

Inventory increment 0 observed; inventory unit still
constructed, owner confirmation pending; accumulation
unmeasured. Owner minutes 0, no queue. Degrees held soul 81 /
vessel 90 / proof 31. Update, not Evolution: no unknown-task
improvement measured. Skill-sync last-50 measured 39/39
synced, 0 waived, 0 blocked (gate exit 0) before this commit.
