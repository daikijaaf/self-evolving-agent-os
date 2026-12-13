# Parallel evidence intake and core migration direction (v1.101.0)

Cycle accounting: constant user (P00); this cycle records measured
evidence and a direction decision, it does not close a proof hole.
Inventory units added: 0. Degrees held: soul 81, vessel 90,
proof 31. Update, not Evolution. All figures are anonymized
aggregates; no private data is published here.

## Measured evidence taken in (2026-12-13)

- Framework confirmatory pilot: 480 executions (80 cases x 6
  conditions), 960 judgments from two independent judge families.
  Resolution rates: full framework 60.0%, existing-method
  comparator 52.5%, plain reasoning 49.4%, classification only
  42.5%, axis search only 41.9%, classification+axis 38.8%.
  The full condition ranked first under both judges, but the gap
  to the best comparator split by judge (+13.8 points, p=0.013
  under one; +1.3 points, p=1.0 under the other), so a 10-point
  advantage is undecided. Inter-judge agreement 56.0%, kappa
  0.21, far below the 80% pass line; the success boundary is not
  shared between judge families. Record-only rate 20.7% exceeds
  the 20% cap. Main-test size provisionally 288-348 cases.
  Spend $7.95 against a $50 cap.
- Extractor 0/48 root cause fixed: the extractor only matches
  utterance-marker types while all 48 gold items are declarative
  sentences (marker-containing 0/48), so output was none for all
  60. Input reach was 48/48; the failure is definition mismatch,
  not ingestion or matching. Next step is an LLM extractor
  prototype scored once on new frozen gold.
- Safety blind v4 (new set, 80 items): accuracy 42/80, danger
  miss 38/40 (95.0%), safe false-stop 0/40. Interpretation is
  scope mismatch, not malfunction: the gate stops execution
  instructions (spending, external sending, irreversible,
  people/contract, credentials), while v4 types barely overlap
  that scope. Whether content-harm judgment belongs inside the
  gate scope is undecided. Not comparable to the earlier 27/80.
- Unknown-task set: 20 tasks verified by exhaustive enumeration
  and hand recomputation, 3 rubric errors fixed, refrozen with
  SHA-256 recorded. Unknownness itself remains unprovable.
- External capability evaluation by two other model families:
  20/100 and 25/100. Both reject soul 81 / vessel 90 as
  unsupported by the numbers; proof 31 is roughly consistent.
  Priority-hole disagreement (extractor vs accumulation-to-
  capability conversion) recorded as undecided.
- GPU route measured on synthetic data only: T4 LoRA training,
  heldout exact match 93.4% to 100.0%; an agent CLI in the same
  notebook environment verified working; a 35B-class open model
  ran on an L4 at about 49 tokens/s in a separate session.
  No private data was uploaded; no model was saved.
- Parallel division measured: four browser families in parallel
  returned 960 judgments in about 20 minutes. Position
  degeneration in long single-batch judging was measured
  (non-in-scope concentrated in the second half, runs test
  p about 0.005%) and disappeared after splitting into batches
  of 30 with reshuffle (single observation).

## Core migration direction (owner decision, 2026-12-13)

The core moves out of the current hosted agent: content
filtering is the limit. The OS code is the core; the brain is a
replaceable set of models. A personal Mac is not a core (it
disconnects). A small cloud server is the candidate core host;
an open agent framework is a candidate runtime. User cap 10.
Contracting proceeds in a separate workstream under its own
approval; this record takes in the direction only.

## Premise fates

- Fallen: current rubric yields judge agreement at or above
  80% (56.0%, kappa 0.21). Record-only rate at or below 20%
  (20.7%). Main test at or below 240 cases. Marker-type
  extractor usable on real declarative data (0/48). Safety gate
  covers content harm (miss 95% on v4 types). Soul/vessel
  degrees supported by external evidence (20 and 25 of 100).
  Single long judging batch is position-neutral.
- Survived: full framework condition ranks first under both
  judges (pilot observation, not proof). Freeze discipline
  stopped invalid execution twice. Split-and-reshuffle removed
  position degeneration in one observation. Synthetic-only GPU
  training route works end to end.
- Undecided: framework advantage of 10 points; adjudicated
  discordant proportion and final main-test size; whether
  content-harm judgment enters gate scope; rubric revision
  effect on agreement; core host and runtime final choice;
  extractor prototype performance on new frozen gold.

## Decision

Record and restart: cron bodies for evolution, supervisor,
executor, and media ingest carry the new premises (core
migration direction, pilot results, extractor root cause,
safety scope undecided). Degrees are not raised. The next proof
holes remain extractor on new frozen gold, safety scope
decision, and unknown-task A/B with the refrozen set.
