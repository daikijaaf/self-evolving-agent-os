---
name: memory-consolidation-forgetting
description: Keep what predicts, archive what does not, delete on owner instruction.
category: Layers
runnable: thought ledger integration
---

# Memory consolidation and forgetting

Keep what predicts, archive what does not, delete on owner instruction.

## Workflow
1. Consolidate episodes to claims with provenance.
2. decay unused.
3. contradiction resolution by evidence.
4. owner-requested forgetting across copies.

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
recall precision; stale claim rate.

## Standing stops
deletion scope owner-confirmed. Spending, external sending, irreversible decisions, and
people-evaluation/contract matters stay with the owner at every
proxy tier. Private data never goes to free routes.

## Implementation status
thought ledger integration. Playbook governs judgment; runnable helpers are tripwires and
bookkeeping, not understanding. Gaps stated, not papered over.
User model (docs/144): modules/user_model.py — attributes with confidence
(below threshold withheld, never stated), yearly/event/session windows kept
separate so an event never rewrites the long-run record, four layers
raw_signal/identity/user_features/memory_profile, decision trace -> user
intelligence -> support-gated context graph (candidates, never laws).
Confidence calibration against owner-confirmed outcomes is unmeasured.
Scale layer (docs/145): modules/user_model_store.py — sqlite persistence,
750-slot registry as initial base with unlimited growth (propose / activate /
deprecate / merge lifecycle, evolution-cycle candidate generation from
unregistered observations, recurring trace WHYs, saturated categories),
batch ingest, support-gated associations, calibration harness (bins/ECE/Brier).
Measured synthetic: 100k observations 11.5k rows/s, associations 15.6 s
(quadratic pair counting is the bottleneck), registry 750 -> 800 in one
evolution cycle. Synthetic calibration only; real calibration unmeasured.
Neural real-data layer (docs/146): modules/neural_real.py — isotonic
calibrator hooked into user_model observe() (owner corrections never
calibrated down, no data = raw flagged uncalibrated), temporal
train/calibration/test training of MLP vs logistic on register outcomes.
Measured 2026-12-15: logistic beat MLP on held-out window, ECE 0.264 raw
and calibration did not help under drift. Shadow/log-only; no gating
until two consecutive windows beat the baseline.
Calibration gap integrity (docs/147): Calibrator flags calibrated
only inside score blocks covered by outcome data; gaps return the
raw score flagged uncalibrated, never nearest-block extrapolation.
bins must be a positive int, bool outcomes are malformed labels,
and a failed refit clears the previous table instead of leaving
stale calibration claiming calibrated.

User-model identity integrity (docs/161): sensitive-attribute
refusal is segment match over separator-canonical names
(mental-health, health_status, user_health refused;
healthcare_spending allowed), source identity canonicalizes so
"owner " cannot be demoted and overwritten by system inference,
invisible/NaN/empty-container values are refused, statement
threshold must stay in (0,1] including after mutation, duplicate
decision traces do not manufacture pattern support, and an
unknown graph window raises instead of reading as no associations.

Thought-ledger canonical identity (docs/162): label votes and
outcome evidence dedupe on canonical identity, not exact
spelling. Labels are identifiers (NFKC, format characters and
all spacing removed, casefold; hyphens preserved), outcome
details are prose (spacing collapsed, not removed), legacy rows
are canonical-compared on both sides, invisible-only thought
text and labels are refused, and empty outcome detail stays
valid. Respelled replay is a retry, never new evidence.

Credibility canonical identity (docs/168): registry keys, origin
and item lookups, and label aggregation in the credibility engine
use the one identity canon (NFKC, format characters stripped,
strip, casefold); display ids are preserved, duplicate canonical
registrations refuse, and invisible-only source/item/label
identities are refused. Respelled votes for one label aggregate
instead of reading contested, and a respelled origin resolves to
its registered prior instead of the unknown prior. A reversibility
dict without a score refuses rather than silently lowering the
decision threshold; only explicit None means no adjustment.

Credibility overflow and evidence-shape integrity (docs/169):
finite huge Beta pseudo-counts and outcome weights are computed
by stable scaling, never raw sums: Beta(1e308, 1e308) trust is
0.5, and contradictory 1e308-weight outcomes read outcome
accuracy 0.5 instead of a nan term collapsing to score 1.0.
Recording an outcome that would overflow stored alpha/beta
refuses before mutating. Evidence lists validate element types
at construction and again at credibility() consumption (lists
are mutable), dict/str evidence refuses with ValueError, None
normalizes to empty, and superseded_by / derived_from /
corroboration source_id share the visible-identity canon.

Credibility row-adapter shape integrity (docs/170): the credibility
adapters over stored rows refuse malformed shapes with ValueError
instead of coercing them. A thought row id is int (SQLite, coerced
to text) or visible text; None/bool/float/list/dict ids and a
missing id refuse rather than manufacturing phantom ids ("None",
"True") or one shared default thought. Label rows are dicts with
label and source; a psych observation ts is a finite non-bool
number; a memory view needs a visible-text tier, finite times,
exact-bool pinned (pinned="false" never pins) and an int
access_count >= 0. Normal row shapes are unchanged.
