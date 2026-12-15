# Scale capacity integrity (v1.156.0)

Constant served: user (P00). The core-migration premise caps the
system at 10 users on a small cloud server; capacity and autoscale
decisions are where that promise binds. A false scale-down is
user-facing latency, and a negative monthly total is a spending
claim. Proof hole closed: capacity/autoscale outputs were
falsifiable only for well-formed inputs; degenerate inputs produced
confident wrong claims instead of refusing. This is gate hardening,
recorded as detached accumulation under docs/87/88, not phase-one
progress. Inventory increment: none claimed. Owner-time cost: zero;
no queue addition. Soul 81 / vessel 90 / proof 31 held.
Update, not Evolution (no unknown-task improvement measured).

## Measured before (2026-12-15 probe, this cycle)

- `decide(queue_depth=nan)` returned hold with desired=1 and started
  a scale-down streak: an unmeasured queue read as low load.
- `decide(monthly_cost_per_agent=-10, monthly_budget=100)` capped
  agents at the minimum: negative cost silently strangled capacity.
- `AutoscalePolicy(target_queue_per_agent=-1)` wanted -10 agents;
  `=0` raised ZeroDivisionError. Negative latency pair was accepted
  as "over target". `current=-5` scaled up from a negative fleet.
- `capacity_plan(owners=True)` planned for 1 owner;
  `owners=0.5` gave 2.5 agents; `replication=-1` gave retained
  -2.2 GB and monthly total -0.02 USD; `node_monthly_usd=-200`
  gave -599.94 USD/month; NaN token price gave NaN monthly total;
  `retention_days=0` / `agents_per_node=0` raised ZeroDivisionError;
  `hot_days > warm_days` silently re-banded storage.

## Premise attack

1. "Inputs are trusted operator levers, validation is the caller's
   job." Fallen: queue depth, utilisation, latency and budget are
   measured signals, not operator constants. A NaN sensor reading is
   unmeasured, and unmeasured is not low (observer core, docs/91).
   Counterexample: the NaN-queue scale-down streak above.
2. "Clamping degenerate values is safer than refusing." Fallen:
   silent clamping is what turned negative cost into a minimum-fleet
   cap with a plausible reason string. Refusal surfaces the broken
   sensor; clamping hides it behind a decision.
3. "A planning estimate needs no input discipline because it is
   labelled an estimate." Fallen: the monthly total feeds spending
   decisions, a standing stop. A negative total is not an estimate,
   it is a false claim in the one place the owner must decide.
4. "Utilisation above 1.0 is degenerate." Survived as allowed:
   overload readings above 1 are real signals; only negative or
   non-finite utilisation refuses. Competition between clamp-to-1
   and accept-as-measured: accept wins, it preserves the overload
   magnitude the scale-up arithmetic needs.
5. "peak_factor below 1 is a legitimate lever." Fallen: the field is
   defined as peak over average; below 1 contradicts its own
   definition and understates concurrency. Refused, not renamed.

## Change

`modules/scale.py`: finite non-bool guards (`_finite`, `_count`)
on AutoscalePolicy construction (agent counts and scale-down
samples are ints, target queue positive, cooldowns >= 0, scale-up
factor >= 1), on `desired`/`decide` signals (current int >= 0,
queue/utilisation finite >= 0, latency and budget inputs as
complete pairs with positive target/cost, finite `now`), and on
every `capacity_plan` lever (owners/replication positive ints,
positive sizing levers, peak_factor >= 1, non-negative prices and
tier rates with exactly hot/warm/cold, 0 < hot_days < warm_days).
Invalid input raises ValueError; no partial plan, no streak change.

## Verification

- `modules/tests/test_scale.py`: 37 tests pass, including 3 new
  integrity tests covering every measured-before shape above and
  asserting the NaN queue leaves the scale-down streak at 0.
- `python3 modules/scale.py` scenario table unchanged.
- Full module discovery from `modules/` shows 11 pre-existing
  loader errors in other test modules (import-style; e.g.
  test_chain passes from repo root, 23 tests OK); none in scale.
  Recorded as observed, not repaired in this cycle.
- Skill-sync gate: this commit carries the SKILL.md section below;
  `--last 50 --enforce` re-run after commit (result in commit cycle
  log). Waiver creep measured 0% before this commit (39/39 synced).

## Undecided

- Whether utilisation should cap at some measured ceiling before
  the step cap: no field data, left uncapped.
- LifecyclePolicy, ComputeScheduler and NodeRegistry in the same
  file were not probed this cycle; their degenerate-input behaviour
  is unmeasured, not claimed clean.
