# Prediction coverage floor (v1.70.0)

Gap: missing.open_without_fresh_prediction was a bare count (62)
with no denominator and no design ceiling. predict_all caps each
triage run at 20 items, so most open items structurally lack a
fresh prediction; the bare count read as coverage failure.

Premise attack:
- "62 without fresh = failure" fell: live aggregates 2026-12-12,
  open 82, 1 ok triage run in the 2h fresh window, 20 distinct
  fresh predictions, without 62 = 82 - 20 exactly, the ceiling.
- "Raise the cap" rejected: cap is a cost/noise design choice;
  widening it to green a metric is the same error as relaxing a
  cadence (docs/64).
- "Demote the count" rejected: a real coverage drop (runs
  overlapping on the same top items, short runs) would go silent.
- "with_fresh = completeness open_total - without" fell during
  implementation: completeness counts NOT done/closed, without
  counts OPEN_STATUSES; a status outside both sets would drift
  the subtraction. Coverage counts OPEN_STATUSES directly.
- Competition: bare count / cap raise / floor+excess measurement.
  Floor+excess won: it separates structural from actionable.

Change: check_invariants gains prediction_coverage {open_total,
with_fresh, without_fresh, fresh_rate (None at 0 open),
fresh_window_hours, triage_runs_in_window,
prediction_cap_per_run (parameter, default 20), max_coverable =
min(open, cap*runs), floor_without_fresh, excess_without_fresh}.
Excess 0 = at ceiling; positive = runs covered fewer distinct
open items than possible; negative = non-triage callers covered
beyond the triage cap. Missing count and violations unchanged.

Backtest (all-data aggregates only): live copy open 82,
with_fresh 20, fresh_rate 0.2439, runs 1, floor 62, excess 0.
Synthetic tests pin ceiling/overlap/beyond-cap/empty. 291
starter tests pass. Proof 31 held; no degree change claimed.
