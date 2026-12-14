# Parallel50 budget/dedupe integrity (v1.132.0)

Constant served: user (P00). Proof hole named: budget-cap and
dedupe validity in modules/parallel50.py; the module whose own
rules are "hard cap ledger; routing refuses paid work past cap"
and "speedup only from measured elapsed" let a NaN charge disable
the cap and masked failed work as deduped success.
Classification: Update, not Evolution; gate hardening is detached
accumulation (docs/87/88), not phase-one progress. Inventory
increment: none observed. Owner time this cycle: 0 minutes; no
queue addition.

## Premise attack
- Premise: BudgetLedger is a hard cap. Counterexamples measured
  2026-12-15: cap NaN accepted a $999 charge; charge NaN made
  spent NaN and a later $999 charge also passed (all NaN
  comparisons False); route_task needs_api="no" took the paid
  route and charged. Fate: fallen.
- Premise: dedupe removes only identical successful work.
  Counterexamples: a duplicate of a failing task returned
  {"result": None, "deduped": True} while done=0; a cached None
  result counted as a miss and re-ran; NaN payloads deduped on a
  non-JSON token. Fate: fallen.
- Premise: scheduler shapes bound capacity. Counterexamples:
  max_inflight=0 deadlocked on a zero semaphore, queue_max=-1
  sliced tasks into the wrong bucket, batch size=-1 returned []
  dropping every item, DedupeCache max_entries=0 raised
  StopIteration on first put, capacity_plan accepted negative
  serial/target and cores=0, metrics(-1, 10) reported throughput
  -10/s, EmptySpinGuard max_stagnant=0 stopped on positive
  evidence and observe(True) reset stagnation. Fate: fallen.
- Premise: budget refusal is contained. Counterexample:
  BudgetExceeded escaped _execute and crashed the whole run,
  leaving in-flight dedupe waiters on a future nobody completes.
  Fate: fallen.
- Premise: hardening this module raises proof. Counterargument:
  no caller outside tests, real parallel throughput claims rest
  on measured runs elsewhere, tuple/list and int/str-key payload
  collisions in the JSON dedupe key remain. Fate: fallen;
  proof 31 held.
- Competition: coerce-to-safe / raise-all / safest-verdict.
  Raise won for shape inputs (a NaN charge is a broken caller,
  silently zeroing it hides spend); per-task error won for
  BudgetExceeded at run time, since one over-cap task must not
  kill unrelated work or orphan waiters.

## Change
One _finite/_pos_int/_flag guard set on every numeric and flag
entry point (flags: True/1 on, False/0/None off, strings never);
sentinel cache lookup so cached None is a hit; dedupe key
allow_nan=False; in-flight dedupe shares the whole outcome
(error stays error, failure is not cached, a later identical
task re-runs); BudgetExceeded is a per-task error; run()
validates task id/payload/priority shapes and duplicate ids
(typed identity, 1 and True distinct). Normal shapes unchanged.

## Backtest
All-logs definition: callers searched repo-wide; parallel50
imported only by its test (proof_micro mentions it in a
docstring, vessel_friction imports it for cold-import timing).
Degenerate shapes above all raise or return per-task errors
after the change; recorded valid shapes unchanged; 504 module
tests pass (including untracked somatic test, not committed).
Degrees held soul 81 / vessel 90 / proof 31.
No consultation with another AI this cycle.
