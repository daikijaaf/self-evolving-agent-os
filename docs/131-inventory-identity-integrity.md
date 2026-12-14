# Inventory identity integrity (v1.134.0)

Constant served: user (P00). Proof hole named: inventory-claim
validity in modules/inventory.py, the ledger that decides whether
a claimed third-party application counts as integral inventory or
only a record. Classification: Update, not Evolution; gate
hardening is detached accumulation (docs/87/88), not phase-one
progress. Inventory increment: none observed (real inventory
stays approximately zero). Owner time this cycle: 0 minutes; no
queue addition.

## Premise attack
- Premise: strip+casefold identity (docs/109) makes same-family
  and owner checks sound. Counterexamples measured 2026-12-15:
  applier "claude" + U+200B and fullwidth spelling both counted
  as inventory against author "claude"; applier "owner"+U+200B
  and fullwidth verifier "owner" counted as inventory; applied
  situation "a"+U+200B counted as outside origin "a". Fate:
  fallen.
- Premise: numeric minutes are a measurement. Counterexamples:
  owner_minutes NaN summed to a NaN total with invalid_minutes 0;
  inf summed as inf; cycle owner_minutes NaN reported
  owner_time_measured=True. Fate: fallen (NaN is a failed
  measurement, docs/91: unmeasured, never measured).
- Premise: exact constant spelling is a hole. Counterexample
  search: " User " classified detached, the safe direction; no
  respelling admitted a detached entry. Fate: survived, kept
  exact (fail-closed).
- Premise: synonym families (e.g. a vendor's two product names)
  are covered. No measured mapping exists and inventing one
  would be a constructed vocabulary; fate undecided, not claimed
  covered. Paraphrased situations likewise undecided.
- Premise: hardening raises proof. Counterargument: callers are
  tests only, real third-party application remains unobserved,
  unit still constructed pending owner confirmation. Fate:
  fallen; degrees held soul 81 / vessel 90 / proof 31.
- Competition: coerce respellings to detached / raise on invalid
  shapes / canonical identity + safest verdict. Canonical won:
  the entry is a claim to classify, not a pipeline to crash;
  invalid minutes become unmeasured with a named problem.

## Change
One _canon (NFKC + format-char strip + strip + casefold) for
every identity: families, judgment, situations, dedupe key,
governor hole/parent/commitment comparison. Finite non-bool
guards on minutes in ledger and cycle accounting; queue shapes
validated (bare string crashed, blank why_owner passed);
non-record entries/cycles classify detached instead of crashing.
Normal shape still counts inventory.

## Backtest
All-logs definition: callers searched repo-wide; inventory
imported only by its test. Degenerate shapes above all
record_only/detached/block after the change; valid shapes
unchanged. Labeled thought data: this doc's premise fates
(fallen/fallen/survived/undecided/fallen).
Degrees held soul 81 / vessel 90 / proof 31.
No consultation with another AI this cycle.
