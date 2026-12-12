# False-overdue aging: violation window vs historical total (v1.69.0)

Gap: false_overdue_on_due_date counted all history. Under the
append-only ledger (rows are evidence, never deleted) the gate
could never return ok=true after the first occurrence, even after
the due_deadline fix. Every other violation can recover (duplicate
assertions age out in 7d, stale jobs run again, orphan/empty are
fixable state); this one could not. A permanently red gate cannot
distinguish a new regression from a fixed one except by count
delta, which trains operators to ignore red.

Premise attack:
- "Historical count as violation keeps pressure on" fell: pressure
  that can never clear is not pressure, it is background. The
  counterexample is the live register: 2 historical rows, fix
  already shipped and pinned by tests, gate still red on this
  check alone.
- "Aging out erases evidence" fell once split: all-time total is
  kept as missing.false_overdue_historical_total (state, not
  health). Nothing is deleted or hidden.
- "7 days is the right window" undecided: it is the existing
  duplicate-assertion relevance window, reused for consistency,
  not measured. Exposed as false_overdue_window_days parameter.

Competition: A keep forever (permanent red), B demote entirely to
missing (new regression raises no violation), C split recent
violation + historical total. C won.

Backtest (live copy, anonymized aggregates): 2 false-overdue rows,
both same day. At now: violation 2, historical 2. Simulated +8d:
violation 0, historical 2 (stale jobs rise in simulation, unrelated).
288 starter tests pass (1 new aging test; existing detection test
now pins now= instead of wall clock, which the window exposed).

Proof 31 held: this makes the gate able to go green, it does not
prove the underlying labeling is right. $0 spent.
