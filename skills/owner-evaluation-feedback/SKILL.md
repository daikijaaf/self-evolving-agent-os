---
name: owner-evaluation-feedback
description: Objective, factual feedback the owner can act on.
category: Layers
runnable: supervisor integration
---

# Owner evaluation and feedback

Objective, factual feedback the owner can act on.

## Workflow
1. Evidence first.
2. third-person distance.
3. one praise one correction with basis.
4. no aggressive coloring.
5. track whether feedback changed outcomes.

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
feedback acted on; overturns.

## Standing stops
none. Spending, external sending, irreversible decisions, and
people-evaluation/contract matters stay with the owner at every
proxy tier. Private data never goes to free routes.

## Implementation status
supervisor integration. Playbook governs judgment; runnable helpers are tripwires and
bookkeeping, not understanding. Gaps stated, not papered over.

## Declarative extractor and brain replaceability (v1.102, docs/99)
Extraction gold is declarative, not marker-shaped: a marker-only
extractor scored recall 0/48. Use modules/declarative_extractor.py:
deterministic declarative fallback with explicit abstention, plus a
replaceable brain adapter whose label is validated against KINDS and
whose invalid output or exception falls back, source and brain_id
recorded. No capability may depend on one hosted model's behaviour
without this measured fallback. Score only against a frozen gold set
(SHA-256 recorded before scoring; score_frozen refuses a retuned
set). Synthetic scores are harness checks, never capability claims;
the proof hole closes only on new frozen human gold scored once.

## Extractor harness integrity (v1.103, docs/100)
A frozen hash guards retuning, not well-formedness. Before any
extractor score is reported: the brain must be named (non-empty
brain_id, required, not optional), gold ids unique, gold labels
inside KINDS, set non-empty. Degenerate shapes produce no score
at all rather than a caveated one; measured 4/4 refused.

## Extractor attribution integrity (v1.104, docs/101)
Attribution runs both ways: a named brain is required (docs/100),
and a declarative score must never carry a brain's name. Refuse a
brain_id with no brain, and refuse a score where the brain made
zero predictions (all rows fell back) instead of issuing the
fallback's score under its name; measured 3/3 refused. Partial
fallback is a system score: report brain_predictions,
fallback_rate, and attribution with it, and compare brains only
at equal attribution.

## Extractor gold-set integrity (v1.105, docs/102)
Distinct ids do not make distinct observations: refuse a duplicate
whitespace-normalized gold line under distinct ids (same gold
inflates n; conflicting gold caps the ceiling arbitrarily) and
refuse an all-none gold set (recall undefined, exact-match quotable
as perfect). Class balance is disclosed via gold_class_counts in
every score, not enforced; real gold is skewed by nature. Measured
4/4 degenerate shapes refused.

## Extractor per-class recall (v1.106, docs/103)
Aggregate recall over skewed gold hides dead classes (measured:
recall 0.9 with decision 0/1). Every extractor score carries
per_class_recall for all KINDS as {gold, correct, recall}, with
recall None for an absent class (unmeasured, never 0 or 1). Quote
per-class rates only with their denominators; no macro average and
no per-class floor until real human gold exists.

## Extractor blank gold line (v1.107, docs/104)
A blank gold row is not an observation: the fallback abstains on
empty input by construction, so gold none on a blank row is a
guaranteed-correct free point (measured: half-empty set scored
n=2, exact 2/2, precision/recall 1.0). Refuse empty or
whitespace-only gold lines whatever the label; degenerate shapes
produce no score rather than a caveated one. Punctuation-only
lines stay undecided, a labeling decision, not a structural
guarantee.

## Extractor canonical duplicate (v1.108, docs/105)
Canonically equivalent gold lines (NFC vs NFD) are one observation
in different bytes: measured, the same risk line in both forms
scored n=2, exact 2/2. Duplicate-line refusal NFC-normalizes before
comparing. Compatibility forms (NFKC, fullwidth vs ascii) and
zero-width insertions are not merged: they may carry meaning, and
the measured zero-width variant deflated recall rather than
inflating n. Encoding robustness is a runtime property, never a
reason to count one labeled text twice.

## Extractor invisible-format duplicate (v1.109, docs/106)
Gold lines differing only by characters that render nothing are one
observation: measured, the same risk line plus ZWSP, word joiner or
BOM at end/mid-word/before-cue scored n=2, exact 2/2 in 9/9 shapes
(cue intact; the docs/105 case deflated only because the cue broke).
Duplicate-line refusal strips U+200B/U+2060/U+FEFF before comparing.
Do not strip all format characters: ZWNJ/ZWJ carry script/emoji
semantics and soft hyphen renders at a break, so those stay
undecided pending a labeling rule, even though they inflated
identically in measurement.
