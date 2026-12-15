# Calibration gap integrity (v1.149.0)

Constant served: user (P00). Proof hole closed: a confidence value
could carry a "calibrated" flag where no outcome data existed, which
is exactly the false-proof shape the proof gate exists to stop.
Inventory unit: "calibrated only where outcome data covers the score"
is now stated and tested; third-party application is not observed, so
this is record_only, inventory stays ~zero/unmeasured. Owner time
cost this cycle: 0 minutes asked. Queue additions: none.

## Premise attack

- Premise: nearest-block extrapolation is calibration.
  Counterexample measured before the fix: fit on scores 0.05/0.95
  with outcomes 0/1 mapped 0.5 to 0.0 flagged calibrated=True.
  No outcome near 0.5 was ever observed. Fate: fallen.
- Premise: constructor inputs are well-formed.
  Measured: bins=0/-1 crashed fit with IndexError, bins=True
  silently meant one bin, bins=2.5/NaN raised TypeError, and bool
  outcomes [True, False] fitted as labels (True == 1). Fate: fallen.
- Premise: a failed refit leaves a usable calibrator.
  Measured shape: the previous table survived a raising refit, so
  stale data kept claiming calibrated. Fate: fallen.
- Premise: isotonic rates inside covered blocks are honest.
  Monotone, support-counted, unchanged. Fate: survived.
- Undecided: interpolation between covered blocks (a real estimator
  choice) is not implemented or claimed; gaps read uncalibrated
  until someone measures an interpolator against held-out outcomes.

## Fix

`modules/neural_real.py` Calibrator: bins must be a positive int
(checked at construction and again at fit, so post-construction
mutation cannot reopen it); bool outcomes rejected; fit clears the
table before validating and assigns only on success; calibrate()
returns the raw score with flag False outside covered blocks
instead of nearest-block extrapolation. Generator inputs to fit
are materialized instead of crashing on len().

Competition idea considered: linear interpolation between block
centers, flagged calibrated. Rejected this cycle: it invents values
in empty regions under the same flag; it can return only with a
held-out measurement showing it beats raw passthrough.

Backtest (all-logs/all-data definition): the degenerate shapes
above were replayed against the pre-fix code (5/5 misbehaved) and
the fixed code (5/5 refused or flagged uncalibrated); module test
suite passes. No private data used; aggregates only.

Degrees held soul 81 / vessel 90 / proof 31. Update, not Evolution:
no unknown-task improvement independently measured.
