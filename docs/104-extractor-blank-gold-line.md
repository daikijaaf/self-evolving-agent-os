# Extractor blank gold line (v1.107.0)

Cycle accounting: constant user (P00). Proof hole named: the frozen
gold set can contain rows that are not observations. docs/102 refused
duplicate lines and all-none sets; a blank line passed both checks.
Measurement pre-registered: a blank row must produce no score at
all; falsifier: the shape below still scores, then rollback.
Inventory units added: 0. Owner minutes requested: 0 (no queue
addition). Degrees held: soul 81, vessel 90, proof 31. Update, not
Evolution. No consultation with another AI this cycle.

## Measured before

- One blank row (gold none) plus one risk row scored n=2,
  exact_match 2/2, precision 1.0, recall 1.0. Half the set was
  empty, and the score was quotable as perfect.
- The blank point is guaranteed by construction: the declarative
  fallback abstains as none on empty input, so gold none on a blank
  row cannot be missed, and gold non-none on a blank row cannot be
  hit. Neither outcome measures extraction.
- Two blank rows were already refused, but only as duplicates of
  each other (docs/102 whitespace normalization); a single blank
  row slipped through.

## Premise attack

- Premise: a blank row is a legitimate observation of an empty
  message, testing abstention discipline. Counterargument: in real
  chat gold an empty line is an export artifact, not a message
  anyone sent; and for the fallback the outcome is fixed before
  scoring, so it discriminates nothing. A brain that labels empty
  input non-none is a runtime-input problem, not a gold-set row.
  Fate: fallen for gold sets; runtime empty handling unchanged.
- Premise: disclose blank rows in the score instead of refusing.
  Counterargument: docs/100-102 settled that degenerate shapes
  produce no score rather than a caveated one, because caveats do
  not travel with quoted numbers. Fate: fallen.
- Premise: punctuation-only or symbol-only lines are the same
  hole. Counterargument: they carry content a labeler chose to
  label, and whether they mean none is a labeling decision, not a
  structural guarantee. Fate: undecided, not refused; recorded as
  the next candidate, not silently expanded.
- Premise: this closes the extractor proof hole. Fate: fallen.
  Real recall is still unmeasured pending new frozen human gold;
  owner labeling decision stays with the owner (docs/100).

## Implemented

- modules/declarative_extractor.py: score_frozen refuses any gold
  row whose line is empty or whitespace-only, whatever its label,
  before hash comparison.
- Tests: 1 new (blank, spaces, tab/newline crossed with gold none
  and risk, 6/6 refused), 13 total in the module, all passing.

## Measured after

- The shape above is refused with the row id named. Synthetic set
  in the module tests scores unchanged (all 13 tests pass; no
  other caller of score_frozen exists outside the module tests).
  Harness check only, not capability evidence.
- Competition idea recorded, not run: canonically equivalent
  lines (NFC vs NFD, zero-width variants) under distinct ids are
  the same observation in different bytes and still inflate n;
  docs/102 left case and punctuation undecided, but canonical
  equivalence carries no meaning difference. Measure before
  refusing.

## Decision

Ship blank-row refusal; keep proof 31. Next step on this hole is
unchanged: new frozen human gold, owner labeling cost, decision
stays with the owner.
