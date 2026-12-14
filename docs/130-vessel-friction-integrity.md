# Vessel friction score integrity (v1.133.0)

Constant served: user (P00). Proof hole named: vessel-score
validity in modules/vessel_friction.py; the module whose purpose
is measuring real operation friction (not size) let a failed
measurement raise the score above a real one.
Classification: Update, not Evolution; gate hardening is detached
accumulation (docs/87/88), not phase-one progress. Inventory
increment: none observed. Owner time this cycle: 0 minutes; no
queue addition.

## Premise attack
- Premise: vessel_score reflects measured friction.
  Counterexamples measured 2026-12-15: speedup NaN and inf both
  scored 88, above the normal measured shape's 86 (min(100, NaN)
  keeps 100 because NaN comparisons are False); speedup -50
  scored 18, True scored 53; benchmark elapsed NaN scored 79,
  -1 and True scored the fast-cycle 86; cost NaN/-5 scored 80,
  False scored the zero-cost 86; missing elapsed_s crashed with
  KeyError. Fate: fallen.
- Premise: _wave shapes bound the simulation it labels.
  Counterexamples: inflight=0 deadlocked on a zero semaphore;
  n=-3 reported throughput -600360.3/s; latency=-1 inflated
  throughput to 32566.7/s; rate_limit=NaN silently disabled the
  simulated limit while the result still carried
  rate_limit_simulated=NaN; inflight=True ran as 1. Fate: fallen.
- Premise: hardening this module raises proof or vessel degree.
  Counterargument: no caller outside its test, real provider
  limits remain unmeasured by the module's own label, and the
  score weights (0.35/0.25/0.2/0.2, provider fixed 50) are
  constructed, not calibrated against outcomes. Fate: fallen;
  degrees held soul 81 / vessel 90 / proof 31.
- Competition: coerce-to-safe (NaN speedup as 0) / raise-all /
  safest-verdict (score 0). Raise won: a NaN speedup is a broken
  measurement pipeline, and silently scoring it 0 hides the
  breakage behind an honest-looking low number (docs/128).

## Change
One _finite/_pos_int guard set on every numeric entry point:
vessel_score requires a dict with finite non-bool speedup,
benchmark elapsed, and cost, all >= 0; _wave requires positive-int
inflight/n/rate_limit and finite latency >= 0; timed/measure
require non-blank string cmd/cwd; measure refuses a non-positive
base throughput instead of dividing by it. Normal shapes
unchanged (measured shape still scores 86).

## Backtest
All-logs definition: callers searched repo-wide; vessel_friction
imported only by its test. Degenerate shapes above all raise
after the change; recorded valid shapes unchanged. Labeled
thought data: this doc's premise fates (fallen/fallen/fallen).
Degrees held soul 81 / vessel 90 / proof 31.
No consultation with another AI this cycle.
