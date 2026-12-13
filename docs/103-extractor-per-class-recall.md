# Extractor per-class recall (v1.106.0)

Cycle accounting: constant user (P00). Proof hole named: the
competition idea recorded and left unrun in docs/102. Aggregate
recall over a skewed gold set hides exactly the classes the
extractor misses, and real chat gold is skewed by nature (docs/102:
balance disclosed, not enforced). Measurement pre-registered: a
dead class inside a high aggregate must be visible in the score
object with its denominator; falsifier: the shape below still
scores without per-class disclosure, then rollback. Inventory
units added: 0. Owner minutes requested: 0 (no queue addition).
Degrees held: soul 81, vessel 90, proof 31. Update, not Evolution.
No consultation with another AI this cycle.

## Measured before

- 9/9 risk rows correct plus 1/1 decision row missed (cue-less
  declarative): n=10, precision 1.0, aggregate recall 0.9.
  gold_class_counts showed decision=1 existed; nothing showed
  decision recall was 0/1. Quoted as "recall 0.9", the dead class
  is invisible.

## Premise attack

- Premise: aggregate recall plus class counts is enough, since a
  reader can reconstruct per-class performance. Counterexample
  measured above: counts give denominators, not correct counts;
  reconstruction is impossible from the score object. Fate: fallen.
- Premise: report a macro average instead. Counterargument: macro
  weights a 1-row class equal to a 900-row class, inventing a
  distribution nobody has; it also collapses back to one quotable
  number that hides which class died. Fate: fallen as a
  replacement; undecided as an addition, not added unmeasured.
- Premise: per-class recall without denominators is enough.
  Counterargument: 0/1 and 0/100 are different evidence; a bare
  rate repeats the docs/102 single-class quoting failure one level
  down. Fate: fallen; gold and correct travel with the rate.
- Premise: absent classes should read 0. Counterargument: absent
  is unmeasured, not failed; 0 would punish a set for a class it
  never claimed to cover, and 1 would reward it. Fate: fallen;
  absent is None.
- Premise: enforce a per-class recall floor. Counterexample: a
  floor is a capability claim, and real recall is still unmeasured
  pending new frozen human gold; a floor set on synthetic data
  would be decoration. Fate: fallen. Disclosure only.
- Premise: this closes the extractor proof hole. Fate: fallen.
  It makes the eventual one-shot human-gold score readable per
  class; it does not produce that score. Owner labeling decision
  stays with the owner (docs/100).

## Implemented

- modules/declarative_extractor.py: every score now carries
  per_class_recall for all KINDS, each {gold, correct, recall},
  recall None when gold is 0.
- Tests: 1 new (dead decision class exposed inside aggregate 0.9;
  absent class None), 12 total in the module, all passing.

## Measured after

- The shape above: aggregate recall 0.9 unchanged, risk
  {gold 9, correct 9, recall 1.0}, decision {gold 1, correct 0,
  recall 0.0}, absent classes recall None.
- Backtest: synthetic frozen set (28 rows, 4 per class) scores
  unchanged in aggregate (exact 28/28, precision/recall 1.0) with
  per-class recall 1.0 at gold=4 for every class; harness check
  only, not capability evidence. No other caller of score_frozen
  exists outside the module tests.
- Competition idea recorded, not run: per-class precision beside
  per-class recall, once human gold shows which classes attract
  false positives; adding it now would be unmeasured symmetry.

## Decision

Ship per-class disclosure; keep proof 31. Next step on this hole
is unchanged: new frozen human gold, owner labeling cost, decision
stays with the owner.
