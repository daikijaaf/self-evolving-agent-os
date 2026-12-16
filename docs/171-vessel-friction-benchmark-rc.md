# Vessel friction benchmark-rc integrity (v1.173.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: benchmark success provenance in
modules/vessel_friction.py vessel_score, under the docs/130 premise
"a failed measurement must never raise the score".
Inventory units added: 0 (no third-party application observed;
records are not inventory). Owner minutes: 0 requested, no queue
addition. Degrees held: soul 81, vessel 90, proof 31. Gate
hardening, not phase progress (docs/87/88). Update, not Evolution:
no unknown-task improvement was independently measured.
Consultation: Claude (claude-opus-4-5-20251101, Anthropic API)
commanded in 2 rounds under the unified chain; Muse fetched,
probed, verified each spec by execution, implemented and tested.
Round 1 chose this gap over the recorded residuals (homoglyph
identity and safety gate-scope undecided, extractor prototype
needs owner spend decision) and strict refusal over score-cap
and provenance-field designs, but its speedup falsifier was wrong
(55 scores 88, not 86), its rc check admitted rc=False, and it
claimed proof 32 with no derivation. Round 2 corrected rc shape,
degrees and classification, reversed the >100 speedup bound to
cap-and-accept saturation, but invented a different API shape
(benchmark/soul/vessel/proof fields) that does not exist in this
module; the verified subset below was implemented against the
actual API.

## Measured before

- Normal {speedup 48, benchmark {elapsed 0.41, rc 0}, cost 0}
  scored 86. Benchmark rc=1 with elapsed 0.01 (fast failure)
  scored 86; rc missing entirely scored 86. rc was never read,
  although timed() returns it and measure() carries it.
- Existing tests built benchmark dicts without rc and expected
  86, so the test contract itself encoded provenance-unknown as
  success. No downstream Python consumer of vessel_score exists
  in modules/starter/benchmark.py (grep measured), so tightening
  breaks no in-repo caller.
- rc=False passes isinstance(int) and == 0, the bool shape the
  module's _finite/_pos_int already refuse elsewhere.
- Speedup 50/55/60/100/1e308 all score 88: the throughput
  component min(100, speedup/50*100) saturates at 50. Commander
  round 2 decided saturation is by design; asserted finite
  speedup provenance, like asserted cost 0 (hardcoded in
  measure()), stays a recorded residual, not closed here.
- elapsed_s=0 scores the max cycle component; timed("true")
  measured 0.0015-0.0026, never 0, so no production path makes
  it. Recorded residual, out of scope this cycle.
  shortest_gated_cycle_s (a wave elapsed, not a gated cycle)
  label and measure() cold_import rc likewise recorded, unchanged.

## Premise attack

- Premise: elapsed time alone evidences a benchmark measurement.
  Counterexample measured: a benchmark that fails in 0.01s
  scored the same 86 as a successful 0.41s run, and faster
  failure is rewarded by the elapsed<2 cycle component.
  Fate: fallen; success provenance (rc) is part of the shape.
- Premise: missing rc is harmless convenience for hand-built
  dicts. Counterexample: provenance-unknown scored identically
  to measured success, and the tests pinned that. Fate: fallen;
  missing rc refuses, tests now carry rc=0.
- Premise: returning 0 for failed measurement is safer than
  raising (design B). Counterexample: 0 is a storable score
  indistinguishable from measured-zero downstream. Fate: fallen
  (commander round 1); strict refusal, no score exists.
- Premise: speedup above the inflight cap must refuse.
  Counterexample: component already saturates at 50, so no
  value above 50 gains more than 50; a bound at 50/60/100 has
  no measured basis (historical 46.9/48.0). Fate: undecided as
  provenance, accepted as saturation; residual recorded above.
- Premise: hardening this score raises proof. Fate: fallen;
  proof 31 held, detached gate hardening (docs/87/88).

## Change

vessel_score requires benchmark_cycle.rc present, exact non-bool
int, == 0, else ValueError, checked before the numeric guards.
Tests: both rc-less fixtures gain rc=0, the elapsed-shape loop
keeps rc=0 so the elapsed guard stays independently falsified,
and a new test refuses rc 1/missing/False/True/"0"/0.0/-1/None.
Normal shapes unchanged: normal dict still 86; live measure()
benchmark rc 0, elapsed 0.4513, speedup 48.1, score 86.

## Competition

Design A strict refusal vs design B score 0 vs design C
provenance field beside the score: B fell on sentinel ambiguity,
C on unenforced second field (commander round 1); A won.
Competition idea (not run): adversarial Unicode fuzz harness
over gate modules (docs/162/163/167 residual, still open).

## Backtest

Labeled thought data is the measured shape table above; no
private data, anonymized aggregates only. Falsifier: rc=1,
missing, or bool rc scoring, normal dict or live measure()
changing, or either suite dropping means rollback; none did.
Suites: modules 641 tests OK, starter 305 tests OK (working
tree includes untracked somatic work and a modified
PILOT-METRICS.md not in this commit).
