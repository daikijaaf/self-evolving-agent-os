---
name: adversarial-security-redteam
description: Attack own gates before others do; paraphrase is the known hole.
category: Governance
runnable: crucible suites integration
---

# Adversarial security and red team

Attack own gates before others do; paraphrase is the known hole.

## Workflow
1. Threat model.
2. bypass suites (paraphrase/synonym/encoding).
3. prompt-injection drills.
4. least privilege.
5. incident response.

## Quality gates
- Preflight spec first (facts in owner's words, governing preferences,
  which constant it serves: user P00 > Revenue P0 > transaction P1,
  authorship/premises, output shape) for substantial work.
- Premise check: list premises incl. agent-created definitions, attack
  each with counterargument + counterexample, state fate
  (survived/fallen/undecided) in conclusion.
- Evidence: primary sources, dates, scale numbers; observed vs
  estimate labeled; unmeasured is not healthy.
- Deliverable in editable format (docx/xlsx/pptx, never PDF as the
  deliverable) with handover notes: choice made and why, one thing
  left out, numbers that will move, what reader may change directly,
  intended reader in one line.
- Record thoughts/labels/weights and prediction where outcome is
  checkable; corrections become human gold.

## Metrics
bypass rate; time to patch.

## Standing stops
testing third parties prohibited. Spending, external sending, irreversible decisions, and
people-evaluation/contract matters stay with the owner at every
proxy tier. Private data never goes to free routes.

## Implementation status
crucible suites integration. Playbook governs judgment; runnable helpers are tripwires and
bookkeeping, not understanding. Gaps stated, not papered over.

## Canonical identity for forbidden-claim gates (v1.165, docs/163)
A forbidden set keyed on exact spelling is a list of spellings,
not a guard. Canonicalize metric/evidence identity before lookup:
NFKC, format/control characters as separators (deleting ZWSP
creates the concatenated bypass "humangold"), every
non-alphanumeric run as one separator. Keep name checks separate
from metric canon: a labeler needs one Unicode letter/digit, so
Japanese names pass and invisible/combining/punctuation-only
names refuse. Concatenation, homoglyphs and synonyms stay
undecided residuals, never claimed closed. Verify a commander's
spec by executing it before implementing; two of three rounds
this cycle failed that check.

## Store copies follow parent contracts (v1.166, docs/164)
A persistence copy of a hardened module is a looser gate until
measured: user_model canonicalized source (docs/161) while the
SQLite store stored "Owner" raw, and its exact-match SQL guard
then let system rows overwrite the owner fix. Canonicalize
identity at the single write point before storage so exact
guards downstream become sound; raise for non-string
source/note/rationale instead of str() coercion, which
manufactures "none"/"true". Guard completeness: a now/timestamp
check must refuse bool, str, NaN and inf as a unit, on every
read path (state, effective, associations), because NaN age
reads as zero decay. Self-reference checks compare canonical
forms, and batch APIs accept any iterable of dicts while
refusing str/bytes/single-dict masquerading as the batch.

## Residual floors and resource caps (v1.167, docs/165)
A recorded residual is a measured hole with a name: close it by
probing the exact parameters left undecided, not by re-auditing
the whole module. Pattern floors match pattern semantics:
why_patterns min_support >= 2 like associations, because support
1 is a trace, not a pattern, while a generator filtering existing
signals may floor at 1. A limit of 0/-1/NaN is a silent no-op
cycle disguised as success; floor limits at 1 and let not
calling mean nothing. Any int that sizes an output structure is
a resource dial: calibrate bins=10**6 built 1,000,000 dicts in
3.13s for one pair, so cap it at measurement precision (1000)
and record sparse output as the contract-changing residual.
Shape errors in one API raise one error type; mixed
ValueError/TypeError for the same bad input is itself a defect.

## Visible-blank commitments (v1.168, docs/166)
strip() does not remove format characters: a proof hole,
measurement, falsifier, why_owner or measurement result made
only of ZWSP/BOM accounted and closed a cycle in the inventory
ledger itself. Blankness for commitment text is visible
blankness: reuse the module canonicalizer (NFKC + Cf-strip) as
a predicate only, never mutating stored text, and let its
non-string "" refuse coerced values (123, True) in the same
check. Visible text containing ZWNJ still counts. A mapping
is not a batch: dict subjects iterated keys as commits where
sibling APIs already refuse mappings. Finite rows can sum to
inf (1e308 + 1e308); a non-finite total is unmeasured (None),
counted-not-crashing per the module contract, never claimed.

## Human-gold provenance/content binding (v1.169, docs/167)
Proxy-flagged rows must never become gold by passing through a
gold entry point: export stripped evidence_kind="proxy" /
human_gold=False into clean gold and score/agreement accepted
such rows at 1.0, so provenance refusal (canonical evidence
identity, human_gold exactly True) sits in the shared rater-map,
not only in export. Id alone does not bind content: where both
sides carry a line, canonical-compare and refuse mismatch;
lineless gold stays legitimate. Lines that are None, non-text or
format-only mint gold for nothing and refuse; ZWSP-only ids
refuse, fullwidth ids stay distinct. Asserted human provenance
is believed, not authenticated (undecided). Proof 31 held;
Update, not Evolution.
