# User model scale: persistence, 750-base evolving registry, calibration (v1.148.0)

Constant: user P00. Proof hole: docs/144 left confidence calibration and
scale unmeasured. This cycle measures both on synthetic data only.
Update, not Evolution. Degrees held: soul 81, vessel 90, proof 31.

## What was built

`modules/user_model_store.py` (stdlib sqlite, no private data):

- Persistence: observations / aliases / traces / registry tables, WAL,
  indexed by (user, window) and (attribute, window). Same hard rules as
  docs/144: confidence in [0,1], below-threshold values withheld, windows
  separate, owner correction wins over system inference in SQL upsert,
  sensitive attributes refused, unobserved = unmeasured.
- Attribute registry: 750 slots = 25 categories x 30, seeded as the
  initial base. 750 is a base, never a cap (owner instruction
  2026-12-15): the registry grows without limit.
- Attribute lifecycle: proposed -> active -> deprecated, plus merged
  (reads resolve to the merge target, history never deleted).
- Evolution cycle `evolve_registry()`: candidate generation from three
  measured sources: (1) observed attributes missing from the registry,
  (2) recurring WHY tokens in decision traces, (3) categories whose
  active slots are >=90% observed (saturated), proposing extension
  slots. Candidates land as `proposed`; activation is a separate step,
  optionally automatic above a measured support floor.
- Calibration harness `calibrate()`: confidence bins vs observed
  accuracy, ECE, Brier. Empty bins report accuracy None (unmeasured).

## Measured (synthetic, seeded, this machine)

Benchmark: `python3 modules/user_model_store.py /tmp/user_model_bench.db`
1000 synthetic users x 100 attributes, 10 archetypes with shared cores.

- Registry seed 750 slots: 0.0043 s
- Batch ingest 100,000 observations: 8.68 s (11,515 rows/s, one transaction)
- Decision traces 5,000: 0.40 s
- Associations (min support 10): 15.58 s, 7,823 candidate pairs,
  top support 164 users. First unpruned version measured 47.5 s with
  zero pairs above support on structureless data; item-support pruning
  plus count-only pair tally brought it to 15.6 s. Still the bottleneck:
  pair counting is quadratic in stated attributes per user.
- State query x100 users: 0.20 s
- Evolution cycle: 1.04 s, 50 candidates proposed, 40 auto-activated at
  support >= 50, registry 750 -> 800 total (790 active, 10 proposed)
- DB size after run: 24,199,168 bytes
- Calibration, well-calibrated synthetic (n=10,000): ECE 0.0059,
  Brier 0.1805. With +0.15 overconfidence injected: ECE 0.1401,
  Brier 0.201. The harness detects the defect it was fed; real
  calibration against owner-confirmed outcomes remains unmeasured.

## Premise attack

- "750 attributes = a good model": undecided. 750 is schema capacity;
  empty slots are unmeasured, not knowledge. What matters is stated
  coverage x calibration, both unmeasured on real data.
- "Registry evolution improves the model": undecided. Candidate
  generation is mechanical (observed-unregistered, recurring WHY,
  saturation); whether activated attributes improve prediction is
  unmeasured. Auto-activation by support alone can entrench noise.
- "Associations at scale are candidates": survived. Support gating and
  candidate labelling held at 7,823 pairs; none is stated as a law.
- "SQLite is enough": survived at 100k observations / 1000 users
  measured; unmeasured beyond that. Pair counting, not storage, is the
  first wall.

## Next proof holes

1. Calibration on owner-confirmed outcomes (real labels, not synthetic).
2. Association pair-counting cost at 750 stated attributes per user.
3. Whether evolved attributes improve held-out prediction vs the base.
