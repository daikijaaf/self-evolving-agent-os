# Human-gold provenance and content binding (v1.169.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: provenance/content validity of
modules/human_gold.py, the human-verified ground truth every
precision/recall and kappa claim rests on (docs/108, docs/125
hardened duplicates/labels/bool ids; provenance and content were
unbound). Inventory units added: 0 (no third-party application
observed; records are not inventory). Owner minutes: 0 requested,
no queue addition. Degrees held: soul 81, vessel 90, proof 31.
Gate hardening, not phase progress (docs/87/88). Update, not
Evolution: no unknown-task improvement was independently measured.
Consultation: Claude (claude-opus-4-5-20251101, Anthropic API)
commanded in 2 rounds under the unified chain; Muse fetched,
probed, verified each spec by execution, implemented and tested.
Round-1 design A (preserve provenance flags in export) failed
verification: no consumer filters preserved flags, direct
score/agreement laundering remained, and its falsifier row broke
the export line-required contract. Round-2 design B (fail-closed
refusal) was implemented against the actual API; its invented file
paths, pytest tests, kind/predicted key confusion and canonical
id matching (which would collide "a-b"/"a_b"/fullwidth ids against
the typed-identity contract of docs/125) were not executed as
written.

## Measured before

- export_rows stripped evidence_kind="proxy" / human_gold=False
  into clean {id, line, kind} gold: proxy evidence laundered by
  exporting. Respellings "Proxy", fullwidth, "pro<ZWSP>xy",
  "owner-proxy" and human_gold 0/"false"/None all exported clean.
- score and agreement accepted proxy-flagged gold rows directly
  at precision/recall and agreement 1.0.
- Content was unbound: score with queue line "pay invoice" vs
  gold line "totally different" (same id) read precision/recall
  1.0; agreement with different lines per rater read 1.0.
- blind_queue accepted line=None and ZWSP+BOM-only line (a labeler
  labelling nothing); export_rows accepted line=123 / ZWSP-only.
- _id_key accepted a ZWSP-only id (strip does not remove format
  characters).

## Premise attack

- Premise: preserving provenance flags prevents laundering.
  Counterexample measured: score/agreement never read the flags,
  and no repo consumer filters exported flags. Fate: fallen;
  refusal at every gold entry point (docs/58/113/163 precedent).
- Premise: lineless gold shape means content cannot be bound.
  Counterexample: lineless is established for agreement/score
  inputs, but where both sides carry a line, different lines are
  different items. Fate: fallen as stated; bind only when both
  lines present, lineless unchanged.
- Premise: a legitimate line edit between queue and gold must
  pass. Counterexample: a typo fix changes the item the human
  judged; gold for the original does not transfer. Fate: fallen
  for substantive edits; canonical respelling (NFKC, format-strip,
  whitespace, casefold, docs/162 form) still binds, hyphens stay
  distinct.
- Premise: canonical id matching (fullwidth = ASCII) closes id
  ambiguity. Counterexample: separator canon collides "a-b",
  "a_b" and "a b", breaking typed identity (docs/125). Fate:
  fallen; ZWSP-only ids refuse, fullwidth ids stay distinct
  (recorded residual, like case-preserved ids in holdout).
- Premise: asserted human_gold=True is authenticated provenance.
  Fate: fallen as before (docs/113); believed, undecided, not
  claimed closed. Unknown extra keys pass (strict schema is a
  breaking audit, deferred). Homoglyph lines consistent on both
  sides pass binding; confusable detection undecided.

## Change

_check_provenance in _rater_map (agreement both sides, score gold,
export, label_interactive prior gold): evidence_kind present with
canon (proxy_labels form, docs/163) != "human_gold" refuses;
human_gold present and not exactly True refuses. _line_canon:
line present must be visible text everywhere; required in
blind_queue/export_rows. Content binding in score/agreement when
both sides carry a line, canonical compare, mismatch refuses.
_id_key requires visible text for string ids.

## Competition

Design A preserve-flags vs design B refuse vs hybrid
preserve+refuse: A fell (no filtering consumer, direct paths
open); hybrid adds output-shape change with no consumer, fell on
complexity; B won, smallest fail-closed change, normal shapes
unchanged. Competition idea (not run): adversarial Unicode fuzz
harness over gate modules (docs/162/163 residual).

## Backtest

Labeled thought data is the measured shape table above; no private
data, anonymized aggregates only. Falsifier: any proxy-flagged,
respelled-provenance, content-mismatched or invisible-line shape
above returning a gold score/export instead of ValueError means
rollback; none did after the change. Normal shapes verified:
lineless agreement/score, clean export {id, line, kind}, blind
strips predicted, punctuation-only line labels. Full suites
re-run in the working tree (counts in CHANGELOG; working tree
includes untracked somatic work not in this commit).
