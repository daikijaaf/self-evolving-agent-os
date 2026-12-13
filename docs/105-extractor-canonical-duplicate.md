# Extractor canonical duplicate (v1.108.0)

Cycle accounting: constant user (P00). Proof hole named: the frozen
gold set can count one observation twice when the same text arrives
in different Unicode bytes. docs/104 recorded this as the competition
idea; this cycle ran it. Measurement pre-registered: a canonically
equivalent duplicate must produce no score; falsifier: the shape
below still scores, then rollback. Inventory units added: 0. Owner
minutes requested: 0 (no queue addition). Degrees held: soul 81,
vessel 90, proof 31. Update, not Evolution. No consultation with
another AI this cycle. Skill-sync accounted rate before this commit:
71.4% (30/42, waived 0); blocked are pre-gate commits leaving the
window, not waivers.

## Measured before

- One risk line in NFC plus the same line in NFD, distinct ids,
  scored n=2, exact_match 2/2, precision 1.0, recall 1.0. The two
  rows are byte-different and text-identical; docs/102 duplicate
  refusal compared whitespace-normalized raw strings and passed.
- A zero-width-space insertion variant also passed duplicate
  refusal and scored recall 0.5 (the insertion broke a cue). It is
  a different shape: not canonical equivalence.

## Premise attack

- Premise: NFC and NFD rows test encoding robustness, a real
  capability. Counterargument: robustness to encoding is a runtime
  input property; as gold rows they are one labeled observation
  counted twice, and the label was assigned to the text, not the
  bytes. Fate: fallen for gold sets; runtime handling unchanged.
- Premise: normalize with NFKC to catch more variants.
  Counterargument: compatibility folding merges fullwidth/ascii,
  circled digits and similar forms that a labeler may have treated
  as distinct content; that is a labeling decision, not a
  structural identity. Fate: fallen; NFC only, NFKC undecided.
- Premise: zero-width variants are the same hole and should be
  refused now. Counterargument: zero-width joiner carries meaning
  in emoji and Indic scripts, and the measured variant changed the
  prediction, so it is not a guaranteed duplicate point. Fate:
  undecided, recorded, not silently expanded.
- Premise: this closes the extractor proof hole. Fate: fallen.
  Real recall is still unmeasured pending new frozen human gold;
  owner labeling decision stays with the owner (docs/100).

## Implemented

- modules/declarative_extractor.py: duplicate-line comparison now
  NFC-normalizes before whitespace collapsing. Hash, scoring and
  runtime extraction are unchanged, so existing frozen hashes and
  synthetic scores are untouched.
- Tests: 1 new (NFC/NFD duplicate refused; fullwidth vs ascii
  compatibility pair still scores n=2), 14 total, all passing.

## Measured after

- The NFC/NFD shape is refused as a duplicate line. Synthetic set
  scores unchanged (14/14 tests pass). Harness check only, not
  capability evidence.
- Competition idea recorded, not run: zero-width and other
  invisible-format insertions under distinct ids; measure whether
  they inflate or deflate before refusing, since the one measured
  case deflated recall rather than inflating n with free points.

## Decision

Ship NFC duplicate refusal; keep proof 31. Next step on this hole
is unchanged: new frozen human gold, owner labeling cost, decision
stays with the owner.
