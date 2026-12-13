# Extractor invisible-format duplicate (v1.109.0)

Cycle accounting: constant user (P00). Proof hole named: the frozen
gold set can count one observation twice when the same text carries
invisible format characters. docs/105 recorded this as the
competition idea; this cycle ran it. Measurement pre-registered: a
duplicate differing only by characters that render nothing must
produce no score; falsifier: the shapes below still score, then
rollback. Inventory units added: 0. Owner minutes requested: 0 (no
queue addition). Degrees held: soul 81, vessel 90, proof 31.
Update, not Evolution. No consultation with another AI this cycle.
Skill-sync accounted rate before this commit: 71.4% (30/42,
waived 0); blocked are pre-gate commits leaving the window, not
waivers.

## Measured before

- One risk line plus the same line with ZWSP (U+200B), word joiner
  (U+2060) or BOM/ZWNBSP (U+FEFF) inserted at end, mid-word, or
  before the cue, distinct ids: 9/9 shapes scored n=2, exact 2/2,
  precision/recall 1.0. The docs/105 zero-width case deflated
  recall only because the insertion broke the cue; with the cue
  intact it inflates n with a free point, as docs/102 duplicates do.
- ZWNJ (U+200C), ZWJ (U+200D) and soft hyphen (U+00AD) inflated
  identically in the same 9 shapes.

## Premise attack

- Premise: strip every format character (category Cf) for the
  duplicate comparison. Counterexample: ZWJ composes emoji
  sequences and Indic conjuncts, ZWNJ separates morphemes in
  Persian/Arabic script, soft hyphen renders at a line break; a
  labeler may have treated those as distinct content. Fate: fallen
  as stated; survives only for ZWSP, word joiner and BOM, which
  render nothing and carry no label meaning in any position
  measured.
- Premise: invisible variants test runtime robustness, a real
  capability. Counterargument: as in docs/105, robustness is a
  runtime input property; as gold rows they are one labeled
  observation counted twice. Fate: fallen for gold sets; runtime
  extraction unchanged.
- Premise: this closes the extractor proof hole. Fate: fallen.
  Real recall is still unmeasured pending new frozen human gold;
  owner labeling decision stays with the owner (docs/100).

## Implemented

- modules/declarative_extractor.py: duplicate-line comparison
  strips U+200B/U+2060/U+FEFF before NFC normalization. Hash,
  scoring and runtime extraction unchanged, so existing frozen
  hashes and synthetic scores are untouched.
- Tests: 1 new (9 invisible shapes refused; ZWNJ/ZWJ/soft-hyphen
  pairs still score n=2), 15 total, all passing.

## Measured after

- The 9 shapes are refused as duplicate lines. Synthetic set
  unchanged (15/15 tests pass). Harness check only, not capability
  evidence.
- Competition idea recorded, not run: variation selectors and
  other default-ignorable code points under distinct ids; measure
  inflate-vs-deflate before refusing, and decide ZWNJ/ZWJ/soft
  hyphen only with a labeling rule, not by structure alone.

## Decision

Ship invisible-format duplicate refusal for the three
render-nothing characters; keep proof 31. Next step on this hole
is unchanged: new frozen human gold, owner labeling cost, decision
stays with the owner.
