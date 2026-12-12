# One open definition (v1.71.0)

Gap: check_invariants counted "open" two ways. Completeness and
missing-field counts used NOT IN ('done','closed'); prediction
coverage used OPEN_STATUSES. Docs/67 noted the subtraction hazard
and worked around it locally; the two definitions remained.

Premise attack:
- "The two definitions are equivalent" fell: they agree only while
  STATUSES is exactly the current six. A future terminal status
  (e.g. archived) added to STATUSES would count as open in
  completeness and not in coverage, with no error anywhere.
- "Write-path validation makes unknown statuses impossible" fell:
  add_item/update_item validate, but migrations, restores, imports
  and direct SQL do not pass through them. An unknown status then
  counted as open in completeness yet was invisible to coverage
  and to every OPEN_STATUSES consumer.
- "Unify only, no new violation" rejected: unknown rows would
  silently vanish from every count instead of surfacing.
- Competition: leave / unify only / unify + unknown_status_items
  violation. The third won: one definition, drift mechanical.

Change: all invariant blocks count OPEN_STATUSES via one helper;
violations gains unknown_status_items = status NOT IN STATUSES.
No other count semantics change.

Backtest (all-data aggregates only): live copy open 82, done 1,
unknown 0; missing 67/64/78, completeness rates and prediction
coverage (20 fresh, floor 62, excess 0) identical to v1.70.0.
Synthetic tests pin unknown-status exclusion from every open
count plus violation, and known-status zero. 293 starter tests
pass. Proof 31 held; no degree change claimed.
