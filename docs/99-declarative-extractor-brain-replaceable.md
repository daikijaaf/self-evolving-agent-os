# Declarative extractor prototype, brain-replaceable (v1.102.0)

Cycle accounting: constant user (P00). Proof hole named: extractor
recall 0/48 on declarative gold (docs/98), under the core-migration
constraint that no capability may depend on one hosted model without
a measured fallback. Inventory units added: 0. Owner minutes this
cycle: 0 requested (no queue addition). Degrees held: soul 81,
vessel 90, proof 31. Update, not Evolution.

## Premise attack

- Premise: an LLM extractor fixes 0/48. Counterargument: without a
  frozen gold set and scoring contract it only moves the definition
  of the label, and it binds a core capability to one brain, which
  the migration direction forbids. Fate: fallen as stated; survives
  only as a replaceable brain behind a validated adapter.
- Premise: declarative cue matching is extraction capability.
  Counterexample measured: "The board settled the matter yesterday"
  abstains (no cue). The synthetic set below was authored with the
  cues, so its score is circular. Fate: fallen as capability;
  survives as a deterministic fallback that abstains instead of
  guessing.
- Premise: a scored gold set can be edited and rescored. Fate:
  fallen by construction: score_frozen refuses a set whose SHA-256
  differs from the frozen hash.

## Implemented

- modules/declarative_extractor.py: deterministic EN/JA declarative
  fallback (action/decision/question/risk/commitment/watchlist,
  abstain as none); brain adapter accepting any callable, validating
  the label against KINDS, falling back on invalid label or
  exception, recording source and brain_id; score_frozen with
  hash guard.
- starter/eval/declarative-synthetic-gold.jsonl: 28 synthetic
  declarative items (4 per kind), manifest with SHA-256
  4749997ef635efced8fe859e41ef38714826f4096c5a297f2e9ddcfd6eb16581.
- Tests: 6 new, covering kinds, valid/invalid/exception brain paths,
  hash refusal on a tampered set, and the paraphrase-abstain limit.

## Measured

- Synthetic frozen set: exact 28/28, precision 1.0, recall 1.0.
  This is a harness check only (cues and set co-authored); it is
  not capability evidence and does not raise proof.
- Brain failure modes measured in tests: invalid label and
  exception both fall back to the declarative result, recorded.
- Real-data recall remains unmeasured for this prototype: the
  0/48 hole closes only when scored once on new frozen human gold
  (declarative), with the brain named. That scoring needs new gold
  labeling; it is not done here and not claimed.

## Competition idea recorded, not run

Same frozen declarative gold, three brains (deterministic fallback,
one hosted model, one open model) scored once each; the fallback is
the floor every brain must beat, and disagreement between brains is
reported, not averaged away. Needs the new gold set first.

## Decision

Ship the prototype and harness; keep proof 31. Next step on this
hole is new frozen human gold, which is an owner-labeling cost and
therefore queued only with why_owner stated, not assumed.
