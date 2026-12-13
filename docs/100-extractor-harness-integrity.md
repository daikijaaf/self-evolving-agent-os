# Extractor harness integrity (v1.103.0)

Cycle accounting: constant user (P00). Proof hole named: the
docs/99 scoring harness could produce an unattributable or
inflated score, which would corrupt the one-shot measurement on
new frozen human gold that the extractor hole (0/48, docs/98)
waits on. Measurement pre-registered: the four degenerate shapes
below must all be refused; falsifier: any still scores, then
rollback. Inventory units added: 0. Owner minutes requested: 0
(no queue addition). Degrees held: soul 81, vessel 90, proof 31.
Update, not Evolution. No consultation with another AI this cycle.

## Measured before (all four allowed)

- Unnamed brain: extract/score_frozen with a brain and no
  brain_id scored precision/recall 1.0 with brain_id None,
  contradicting the module's own claim that a score can never be
  attributed to an unnamed model. Under brain replaceability
  (docs/98) such a score cannot be compared or reproduced.
- Duplicate gold ids: one row repeated 5 times scored n=5,
  exact 5, precision 1.0; duplicates silently inflate n.
- Invalid gold label ("bogus"): scored silently as a false
  negative, recall 0.0, instead of refusing malformed gold.
- Empty gold set: returned n=0 with precision/recall None,
  a score-shaped object for no measurement.

## Premise attack

- Premise: the frozen hash alone makes a score trustworthy.
  Counterexample measured above: hash-matched duplicate,
  invalid-label, and empty sets all scored. Fate: fallen; the
  hash guards retuning, not well-formedness.
- Premise: recording brain_id when supplied is enough.
  Counterexample: the unnamed-brain score above. Fate: fallen;
  attribution must be required, not optional.
- Premise: stricter validation risks rejecting real gold.
  Counterargument: unique ids, labels in KINDS, non-empty set,
  and a named brain are properties any legitimate frozen set
  already has; the synthetic set (28 items) still scores 28/28
  unchanged. Fate: survived for these four checks; further
  strictness (e.g. duplicate lines under distinct ids, class
  balance) is undecided and not added unmeasured.
- Premise: this closes the extractor proof hole. Fate: fallen.
  Real recall remains unmeasured until scored once on new frozen
  human gold with a named brain; that needs owner labeling
  (why_owner: only the owner can supply human gold for his own
  declarative data), queued as a decision, not assumed.

## Implemented

- modules/declarative_extractor.py: a brain without a non-empty
  brain_id raises ValueError; score_frozen refuses a non-list or
  empty gold set, rows without a non-empty string id or string
  line, duplicate ids, and gold labels outside KINDS, before the
  hash check.
- Tests: 2 new (unnamed brain refused in extract and
  score_frozen; duplicate/invalid/empty gold refused), 8 total
  in the module, all passing.

## Measured after

- Four degenerate shapes: 4/4 refused with named reasons.
- Backtest over the repo: no other caller of extract or
  score_frozen exists outside the module tests, so nothing
  breaks; synthetic frozen set still scores as before.
- Competition idea recorded, not run: when human gold exists,
  score the deterministic fallback and each named brain once on
  the same frozen set; any brain that cannot be named, or any
  set that fails these checks, produces no score at all rather
  than a caveated one.

## Decision

Ship the harness guard; keep proof 31. The next step on this
hole is unchanged: new frozen human gold, owner labeling cost,
decision stays with the owner.
