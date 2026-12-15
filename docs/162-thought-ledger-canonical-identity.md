# Thought-ledger canonical identity (v1.164.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: weight and label-vote integrity of
modules/thought_ledger.py, the labeled thought data weights move on.
Inventory units added: 0 (no third-party application observed;
records are not inventory). Owner minutes: 0 requested, no queue
addition. Degrees held: soul 81, vessel 90, proof 31. Gate
hardening, not phase progress (docs/87/88). Update, not Evolution:
no unknown-task improvement was independently measured.
Consultation: Claude (claude-opus-4-5-20251101, Anthropic API)
commanded in 3 rounds under the unified chain; Muse fetched,
probed, implemented and verified. Round-1 spec named functions
that do not exist and would have rejected the legitimate empty
detail; round-2 corrected it against the actual API; round-3
chose dual canonical forms after a measured residual (below).

## Measured before

- Outcome replay dedupe was exact detail match: details
  "evidence A", "evidence a", "evidence  A", "evidence<ZWSP> A"
  and "evidence-A" each returned True and moved weight
  0.3 -> 0.8. Respelled replay was new evidence.
- Label one-source-one-vote was strip+casefold: "user first",
  "user-first", "user<ZWSP>first" and "USER  FIRST" from one
  source became 4 distinct labels.
- Invisible-only thought text (ZWSP+BOM) was accepted; blankness
  was strip()-blank.
- label_state(True) returns thought 1 labels (bool id unchecked;
  weight() validates). Commander ruled this out of scope this
  cycle; recorded, not fixed.

## Premise attack

- Premise: respelling variants are always the same evidence.
  Counterexample: "re-sign" vs "resign"; hyphen can carry meaning.
  Fate: fallen for hyphens; "evidence-A" and "user-first" stay
  distinct identities, recorded undecided rather than merged.
- Premise: one canonical form fits labels and details.
  Counterexample measured in round 3: whitespace-collapse left
  "user<ZWSP>first" -> "userfirst" as a second vote beside
  "user first", while removing all spacing from prose details
  would merge "a b" with "ab" and could block a legitimate
  second outcome. Fate: fallen; dual forms (below).
- Premise: legacy rows need migration. Counterexample: dedupe
  and label checks can canonicalize both sides at comparison
  time. Fate: fallen; forward-only, no history rewrite, legacy
  respelled rows still block respelled replays/re-votes.
- Premise: invisible-only text can be a legitimate placeholder.
  Counterexample search found none: it carries no judgment a
  third party could verify. Fate: survived; refused for thought
  text and labels. Empty outcome detail stays valid (it is the
  documented default) and dedupes with blank respellings.

## Change

_canonical_text (detail identity, visible-text check): NFKC,
format characters removed, whitespace runs collapsed, casefold.
_canonical_label (label identity): the same, then all spacing
removed, because labels are identifiers and spacing carries no
label meaning. add() refuses invisible-only text; label() stores
the canonical label and canonical-compares legacy rows before
inserting; outcome() canonical-compares stored details on both
sides. Original detail text is still stored.

## Residual, undecided

- Detail "evidence-A" (hyphen) and "evidence<ZWSP>A" (format
  character as separator, canonical "evidencea") still count as
  distinct details and move weight; measured after the change.
  Merging them risks merging genuinely distinct evidence;
  undecided, not claimed closed.
- Combining-mark-only text and label_state bool id: unaddressed.
- Competition idea (commander, not run): adversarial Unicode
  fuzz harness generating respelling variants to probe
  canonicalization escapes across modules.

## Backtest

Full test suite re-run after the change (count in CHANGELOG);
4 new tests cover invisible-only refusal, outcome respelling
dedupe, empty-detail dedupe, and label one-vote incl. legacy
rows. No private data; anonymized aggregates only.
