# Intervention measurement integrity (v1.122.0)

Cycle accounting: constant user (P00), via the proof gate that decides
whether owner load fell and whether a change may be called Evolution.
Proof hole named: validity of modules/intervention_measurement.py
(intervention classes, autonomy rates, independent task measurement,
evolution classification, ablation deletion). Inventory units added:
0. Owner minutes requested: 0 (no queue addition). Degrees held:
soul 81, vessel 90, proof 31. Update, not Evolution; gate hardening
is not phase-one progress (docs/87/88). No consultation with another
AI this cycle.

## Measured before

Run directly against the module. classify_evolution with every flag
the string "no" returned "Self-Evolution": the strongest claim in the
OS from five negations, by truthiness. classify_intervention("no",
"yes") was necessary_appropriate; occurred="no" counted unnecessary
with rate 1.0. autonomy_metrics gave adoption/correct/resolution
rates 1.0 from "no" strings and value_per_resolved NaN/inf.
IndependentTaskMeasurement accepted success="no" as success,
duplicate and blank task ids, duration NaN (median NaN), cost -100
and inf (cost_per_success inf), unknown_task="no" as unknown: a
success_rate 1.0 manufactured from invalid rows.
ablation_deletion_decision(NaN, NaN, NaN, 10, safety_delta=NaN,
restorable="no", interaction_checked="no") returned delete True with
no reasons: NaN comparisons are all False, so every guard passed.
Negative margin/sample also deleted.

Falsifier pre-registered: any invalid shape still claiming
Self-Evolution, a rate, a success, or delete=True means rollback.

## Dialectic and premise attack

- Thesis: callers pass real booleans, truthiness is fine. Antithesis:
  measured above, "no" is exactly what a serialized or hand-written
  record produces, and it inverted every verdict. Fate: fallen;
  only exact True/False count, invalid is unmeasured or refused.
- Premise: NaN delta means no measured drop, so deletion is safe.
  Attack: NaN is a failed measurement; docs/91 unobserved is
  unmeasured, never zero. Deleting on it destroys the component the
  measurement failed to judge. Fate: fallen; invalid blocks deletion
  with a named reason.
- Premise: duplicate task rows are retries and harmless. Attack: a
  duplicated success doubles its weight in success_rate; identity
  was already the defect in docs/108/109. Fate: fallen; duplicate
  and blank ids raise. Retry-with-same-id semantics undecided: no
  in-repo caller retries, so refusal is visible, not silent.
- Premise: this closes the owner-load / Evolution proof hole.
  Attack: it only stops invalid shapes claiming; real intervention
  counts and unknown-task advantage stay unmeasured. Fate: fallen
  as a closure claim; proof 31 held.

## Competition

Three fixes: (1) coerce strings "yes"/"no" at the boundary,
(2) raise on every invalid shape, (3) safest verdict per function
(unclassified / unmeasured / demote / refuse row / block deletion).
(1) fell: invents a vocabulary no caller agreed to, alias spellings
reopen it. (2) fell for classifiers: one bad record would crash a
whole report instead of counting unclassified. (3) won, matching
docs/115: classifiers demote, measurement rows raise so a bad row
never enters the aggregate.

## Implemented

Exact-bool guards throughout; intervention_report no longer coerces
with bool() and counts non-dict records unclassified; autonomy rates
judge only exact bools, value only finite numbers on resolved=True;
record_task raises on blank/duplicate id, non-bool flags, negative or
non-finite duration/cost, non-dict interventions; classify_evolution
counts only exact True; ablation requires finite delta, margin >= 0,
integer sample sizes with min_n > 0, finite safety delta, and exact
True restorable/interaction_checked. Backtest: in-repo callers are
the module tests only; valid shapes unchanged (existing tests pass).
Labeled thought data this cycle is the measured shape table above.
