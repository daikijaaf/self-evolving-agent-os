# Credibility temporal integrity (v1.155.0)

Constant served: user (P00). Proof hole closed: credibility is the
one score every other quantity derives from (docs/26), and scoring
as of a past time is how backtests (all Muse logs/data definition)
evaluate it; future evidence leaking into a past score contaminates
every such measurement. Inventory unit: "evidence counts only at or
after its timestamp; source trust is as-of the scoring time" is now
stated and tested; third-party application is not observed, so this
is record_only, inventory stays ~zero/unmeasured. Owner time cost
this cycle: 0 minutes asked. Queue additions: none. No consultation
with another AI this cycle.

## Premise attack

- Premise: evidence lists contain only evidence that has happened
  by scoring time. Counterexample measured before the fix: an item
  scoring 0.821262 at now=0 rose to 0.872686 after a corroboration
  stamped one year ahead, to 0.933986 after a future outcome
  (weight 10), and fell to 0.405262 after a future correction.
  Fate: fallen. Corroborations, outcomes and corrections with
  at > now are ignored and counted in future_evidence_ignored.
- Premise: source trust is a present-tense scalar, safe to read in
  a past score. Measured: the future correction above also mutated
  source trust 0.8 -> 0.666667 inside the now=0 score. Fate:
  fallen. Source records timestamped events; trust_at(now) replays
  prior + events at or before now. Direct calls without at stamp
  epoch 0, matching every default now.
- Premise: a validation anchor in the future freshens the present,
  and revalidation may move the anchor anywhere. Measured: future
  revalidate kept freshness 1.0 at now=0 and discounted the
  correction as addressed. Fate: fallen. The anchor as of now
  ignores future validations; the engine refuses anchor-backward
  revalidation and evidence predating the item.
- Premise: ranking weights are caller policy, sign included.
  Measured: credibility_weight=-1 ranked credibility 0.1 first
  (combined 9.0 over 0.9's 1.0); both weights zero ranked by id
  alone. Fate: fallen; weights >= 0, at least one > 0,
  min_credibility in 0..1.
- Premise: row shapes coerce safely. Measured: derived_from="abc"
  became parents ('a','b','c'); thought row synthetic="false"
  became True (bool of a non-empty string), flipping synthetic
  isolation; update_source="no" still moved source trust; a label
  vote stamped a year ahead settled the label at now=0. Fate:
  fallen; strict shapes, future votes uncast.
- Premise: normal paths unchanged. Measured after fix: past score
  identical with and without future evidence (0.821262),
  source_trust 0.8, future_evidence_ignored 3; all module tests
  pass (479 tests, run per-file from repo root). Fate: survived.
- Undecided: items created in the future scored before creation
  (age clamps to 0; refusing may break scheduled-item views), and
  canonical duplicate item/source ids ("Fact" vs " fact " both
  register; independence keys already canonical). Recorded, not
  silently expanded.

## Backtest

All-logs/all-data definition: the measured before/after shapes
above are the baseline and the result on the same inputs; no
private data used or published, anonymized counts only. Degrees
held: soul 81 / vessel 90 / proof 31. Update, not Evolution: no
unknown-task improvement independently measured.
