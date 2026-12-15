# Registry / lifecycle / scheduler integrity (v1.157.0)

Constant served: user (P00). Quorum, deletion eligibility and job
scheduling are where a degenerate signal becomes a user-facing
act: a write allowed without quorum, data deleted, a job silently
never running. Proof hole closed: the three classes docs/154 left
explicitly unprobed (NodeRegistry, LifecyclePolicy,
ComputeScheduler) claimed outcomes for degenerate inputs instead
of refusing. Gate hardening, recorded as detached accumulation
under docs/87/88, not phase-one progress. Inventory increment:
none claimed. Owner-time cost: zero; no queue addition.
Soul 81 / vessel 90 / proof 31 held. Update, not Evolution
(no unknown-task improvement measured).

## Measured before (2026-12-16 probe, this cycle)

- `register(capacity=nan)` was accepted; summary reported
  `alive_capacity: nan`. `roles="ledger"` stored per-character
  roles, so role lookup silently missed. `status(now=nan)`
  returned "dead"; a node registered at t=100 read "alive" at
  t=0 (future heartbeat counted for quorum).
  `partition_view("ab")` iterated the string as two node ids.
  `heartbeat(load=True)` stored load 1.0.
- `tier_for(age_days=nan)` returned "cold" (archive transition
  from an unmeasured age); negative age read "hot";
  `pinned="no"` pinned. Negative tier rate made
  `monthly_cost(-10, "hot")` return +10. `plan` with
  `retention_days=-1` listed the object delete-eligible;
  `legal_hold="no"` was truthy and blocked deletion by accident
  of spelling; negative size gave negative tier GB and costs.
- `ComputeScheduler(max_queue=-1, aging_per_minute=-10,
  max_running_per_owner=0)` constructed cleanly: negative aging
  defeats the anti-starvation mechanism it configures.
  `submit(Job(cpu=nan, gpu=True, duration_s=-5, deadline=nan))`
  was accepted and then never scheduled (silent starvation, no
  rejection). Blank job/owner ids and `priority=True` scheduled
  normally. `effective_priority(now=inf)` returned nan.
  Re-adding a worker id silently overwrote its capacity.

## Premise attack

1. "These are operator-internal classes; callers validate."
   Fallen: heartbeat age, load, object age/size, queue signals
   are measured inputs, same class as the NaN queue in docs/154.
   Counterexample: `retention_days=-1` reaching delete-eligible
   is one sign error away from a deletion list.
2. "A future heartbeat is clock skew; counting it alive is
   harmless." Fallen for quorum: alive is the input to
   `has_quorum`, so skew on one side manufactures majority.
   Competition: raise vs "suspect" vs "alive". Suspect wins:
   raising breaks summary under skew, alive leaks future
   evidence into a past decision (docs/153), suspect is
   conservative for quorum without claiming death.
3. "Legal hold failing closed on any truthy value is safe."
   Fallen as stated: `legal_hold="no"` blocking deletion is
   safe-direction but unmeasured; the symmetric spelling
   `legal_hold=0` on a held object deletes. Exact-bool makes
   the hold a stated fact, not a spelling accident.
4. "Duplicate worker registration is a capacity update."
   Fallen: overwriting capacity under running jobs makes free
   capacity arithmetic lie with no record. Refuse; an operator
   update path can be designed explicitly if needed.
5. "Validation at submit is enough." Fallen: Job/Worker are
   mutable dataclasses; `job.cpu = nan` after submit re-entered
   the silent-starvation shape. `schedule` revalidates queue
   and workers before assigning.

## Labeled thought data (input -> required label)

- retention_days=-1, age=10 -> refuse (never delete-eligible)
- age_days=nan -> refuse (never "cold")
- status at t < last_heartbeat -> "suspect" (never "alive")
- job cpu=nan -> refuse at submit; mutated to nan -> refuse at
  schedule
- aging_per_minute=-10 -> refuse at construction
- legal_hold="no" / pinned="no" -> refuse (exact bool only)

## Change

`modules/scale.py`: `_name` (non-blank, format-char-only ids
refuse) and `_exact_bool` helpers beside the existing
`_finite`/`_count`. NodeRegistry: finite thresholds/capacity/
now/load, roles as a collection of names, reachable_ids as a
collection (never a string), future heartbeat reads "suspect",
re-register clock cannot go backwards. LifecyclePolicy: rates
exactly hot/warm/cold, finite non-negative; access thresholds
are counts with hot >= warm; age/size/retention finite
non-negative; pinned/legal_hold exact bool; unknown tiers
refuse. ComputeScheduler: max_queue >= 1, aging finite
non-negative, per-owner cap >= 1; worker/job validated at
add/submit and revalidated at schedule; duplicate worker id
refuses.

## Verification

- `modules/tests/test_scale.py`: 40 tests pass, including 3 new
  integrity tests covering every measured-before shape above.
  The 37 pre-existing tests pass unchanged: the regression
  backtest over prior well-formed behaviour shows no change.
- `python3 modules/scale.py` scenario table unchanged.
- Skill-sync gate: this commit carries the SKILL.md section;
  `--last 50 --enforce` re-run after commit (result in cycle
  log). Waiver creep measured 0% before this commit
  (39/39 synced, 0 waived).

## Undecided

- Whether an explicit worker capacity-update operation should
  exist (drain-then-replace semantics): no field need measured.
- Clock-skew tolerance window for heartbeats (suspect vs a
  bounded alive grace): no field data, left at zero grace.
- ConsistentHashRing, ShardedLedger, SkillRegistry and
  ConsentGate in the same file were not probed this cycle;
  their degenerate-input behaviour is unmeasured beyond prior
  cycles, not claimed clean.
