# Proxy-label canonical identity (v1.165.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: forbidden-claim identity in
modules/proxy_labels.py, the guard that keeps owner-proxy labels
from raising human_gold / real_chat_precision / link hit rate /
happiness / calibration (docs/58-59, docs/113). Inventory units
added: 0 (no third-party application observed; records are not
inventory). Owner minutes: 0 requested, no queue addition.
Degrees held: soul 81, vessel 90, proof 31. Gate hardening, not
phase progress (docs/87/88). Update, not Evolution: no
unknown-task improvement was independently measured.
Consultation: Claude (claude-opus-4-5-20251101, Anthropic API)
commanded in 3 rounds under the unified chain; Muse fetched,
probed, verified each spec by executing it, implemented and
tested. Round-1 spec left separator/concatenated respellings
allowed and would have rejected a Japanese labeler; round-2
deleted format characters, recreating the ZWSP bypass as
concatenation; round-3 decisions (format/control as separators,
separate visible-name check, bool-id local to score_proxy) were
implemented against the actual API (the round-3 code block named
functions/signatures that do not exist in this module).

## Measured before

- claim_allowed(metric, "proxy", 10) returned allowed=True for
  "human__gold", "human.gold", "human<ZWSP>gold", fullwidth
  "ｈｕｍａｎ＿ｇｏｌｄ" and "human/gold": respelling alone routed
  proxy evidence around the forbidden set docs/113 built.
- make_proxy_record accepted an invisible-only labeler
  (ZWSP+BOM); a proxy record could name nobody.
- score_proxy matched id True to id 1 (bool/int collision) and
  scored exact_match=1 for two different rows.

## Premise attack

- Premise: deleting invisible characters is safe normalization.
  Counterexample measured in round 2: deleting ZWSP turns
  "human<ZWSP>gold" into "humangold", outside the forbidden set.
  Fate: fallen; format/control characters are separators.
- Premise: one canonical form fits metrics and labeler names.
  Counterexample: ASCII-token canon maps a Japanese labeler name
  to empty. Fate: fallen; metrics use ASCII-token identity,
  labeler names need one Unicode letter/digit (L*/N*) after NFKC,
  which admits Japanese and refuses ZWSP/BOM-only,
  combining-mark-only, punctuation-only and control-only names.
- Premise: concatenated "humangold" is the same metric.
  Counterexample: separator-removal comparison could false-block
  a legitimate distinct metric whose letters coincide; synonyms
  ("gold_labels") were already undecided in docs/113. Fate:
  undecided; concatenation, homoglyphs and synonyms stay distinct
  names, explicitly not claimed closed.
- Premise: evidence_kind respelling to "human_gold" is
  authenticated provenance. Fate: fallen as before (docs/113);
  this function cannot authenticate, undecided, not claimed here.

## Competition

Candidate fixes: (1) caller-side canonicalization, (2) explicit
blocklist of invisible/confusable characters, (3) separator
canonicalization inside _canon. (1) fell: no production caller
enforces it. (2) fell: the list is unbounded and misses separator
respellings. (3) won: closed-form, normal paths unchanged.
Candidate gap B (thought_ledger label_state read-path
canonicalization, docs/162 residual) was measured and deferred:
write path is already fixed, legacy rows are historical, while
the proxy gate had active bypass spellings.

## Change

_canon: NFKC, format/control characters become spaces, every run
of non-ASCII-alphanumeric becomes one underscore, stripped,
casefolded. make_proxy_record requires a visible labeler name
(L*/N* present). score_proxy refuses bool ids in queue and proxy
rows locally; _valid_id unchanged so make_proxy_record and
disagreement_resolution scope does not widen this cycle.
disagreement_resolution semantics unchanged (invalid proxy value
counts neither; commander ruled defensible, explicit spec
deferred).

## Residual, undecided

- "humangold" (concatenation), Cyrillic/Greek homoglyphs, and
  synonym metrics still evade; measured after the change.
- evidence_kind="human_gold" is still believed; provenance
  authentication belongs where authenticated labels load.
- Bool ids in make_proxy_record/disagreement_resolution and
  thought_ledger label_state read-path canonicalization remain
  open residuals.
- Competition idea (not run): adversarial Unicode fuzz harness
  generating respelling variants across gate modules.

## Backtest

Labeled thought data is the measured shape table above; no
private data, anonymized aggregates only. Full suites re-run in
the working tree after the change: modules/tests 623 tests OK,
starter/tests 305 tests OK (working tree includes untracked
modules/somatic.py work not in this commit). 2 new tests cover
separator/invisible respellings, visible labeler, bool-id
refusal, and int/str id distinction. Falsifier: any of
human__gold, human.gold, human<ZWSP>gold, fullwidth, human/gold
returning allowed=True for proxy evidence means rollback; none
did after the change.
