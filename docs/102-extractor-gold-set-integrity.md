# Extractor gold-set integrity (v1.105.0)

Cycle accounting: constant user (P00). Proof hole named: docs/100
and docs/101 left duplicate lines under distinct ids and class
balance undecided. Both sit on the pending one-shot measurement on
new frozen human gold: a set that double-counts one observation, or
contains no extractable row at all, corrupts the recall number the
extractor hole (docs/98, recall 0/48) is judged by. Measurement
pre-registered: the shapes below must be refused and class balance
must be disclosed in the score object; falsifier: any shape still
scores, then rollback. Inventory units added: 0. Owner minutes
requested: 0 (no queue addition). Degrees held: soul 81, vessel 90,
proof 31. Update, not Evolution. No consultation with another AI
this cycle.

## Measured before

- Same line, distinct ids, same gold: n=2, precision/recall 1.0.
  One observation counted twice; docs/100 closed duplicate ids but
  not duplicate lines.
- Same line, conflicting gold (risk vs none): exact 1/2,
  precision 0.5, recall 1.0. The ceiling is set by the contradiction,
  not by the extractor, and which label is right is unknowable from
  the set.
- Whitespace variant of the same line: n=2, 1.0, same inflation.
- All-none gold: exact 2/2 with precision and recall both None.
  Quotable as a perfect exact-match score while measuring no
  extraction at all; recall, the quantity in question, is undefined.
- Single-class non-none gold: precision/recall 1.0 with nothing in
  the score object saying only one class was present.

## Premise attack

- Premise: distinct ids make rows distinct observations.
  Counterexample measured above. Fate: fallen.
- Premise: duplicate lines are intentional weighting. Counterargument:
  weighting hidden in row repetition is indistinguishable from an
  accident, and the frozen hash cannot tell them apart. An explicit
  weight field would be a different contract; no measured need.
  Fate: fallen as a defense of duplicates; explicit weighting
  undecided, not added unmeasured.
- Premise: silently deduplicate instead of refusing. Counterargument:
  dedupe changes n against the frozen manifest and hides a labeling
  error (conflicting gold) that the owner should see before the
  one-shot run, not after. Fate: fallen; refuse with a named reason.
- Premise: enforce class balance. Counterexample: real chat gold is
  skewed by nature; a balanced set would measure a distribution
  nobody has. Fate: fallen. Balance is disclosed, not enforced,
  except the degenerate all-none case where recall is undefined.
- Premise: normalize case and punctuation too. Fate: undecided.
  Whitespace collapse is safe for chat lines; case and punctuation
  can carry meaning, and no measured duplicate of that shape exists.
  Not added unmeasured.
- Premise: this closes the extractor proof hole. Fate: fallen.
  Real recall remains unmeasured until scored once on new frozen
  human gold with a named brain; owner labeling, decision stays
  with the owner (why_owner recorded in docs/100).

## Implemented

- modules/declarative_extractor.py: score_frozen refuses a duplicate
  whitespace-normalized line under distinct ids (same or conflicting
  gold) and refuses an all-none gold set. Every score now carries
  gold_class_counts for all KINDS, zeros included, so a single-class
  1.0 cannot be quoted as general recall.
- Tests: 1 new (duplicate, conflicting, and all-none shapes refused;
  single-class scores with counts disclosed), 11 total in the
  module, all passing.

## Measured after

- Four degenerate shapes: 4/4 refused with named reasons.
- Single-class set scores with gold_class_counts risk=2 and zeros
  for the absent classes.
- Backtest: the synthetic frozen set (28 rows, 4 per class, 0
  duplicate lines) scores unchanged; no other caller of score_frozen
  exists outside the module tests.
- Competition idea recorded, not run: when human gold exists, report
  per-class recall beside the aggregate; an aggregate over a skewed
  set hides exactly the classes the extractor misses.

## Decision

Ship the gold-set guard; keep proof 31. The next step on this hole
is unchanged: new frozen human gold, owner labeling cost, decision
stays with the owner.
