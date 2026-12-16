# User-model-store residual integrity (v1.167.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: the three residuals docs/164 left undecided in
modules/user_model_store.py (why_patterns min_support,
generate_candidates limit, calibrate bins bound). Inventory units
added: 0 (no third-party application observed; records are not
inventory). Owner minutes: 0 requested, no queue addition.
Degrees held: soul 81, vessel 90, proof 31. Detached gate
hardening, not phase progress (docs/87/88). Update, not
Evolution: no unknown-task improvement was independently measured.
Consultation: Claude (claude-opus-4-5-20251101, Anthropic API)
commanded in 3 rounds under the unified chain; Muse fetched,
probed, verified each spec by executing it, implemented and
tested. Round-1 spec assumed 3-tuple calibration pairs
(confidence, outcome, weight), unicode error messages, pytest
tests and a pyproject version; the actual contract is 2-tuples
(confidence, correct), the module _valid_count message shape,
unittest and a VERSION file. Round-2 accepted those corrections
and recorded dict-as-pairs as a residual.

## Measured before

- why_patterns(min_support=0), -1 and True returned a why seen in
  a single trace labeled a "pattern" (support 1); min_support=1.5
  silently acted as a 2-floor; min_support=NaN returned [] (no
  patterns measured, disguised as none exist); "2" and None
  raised raw TypeError.
- generate_candidates(limit=0), -1 and NaN silently generated
  nothing (an evolution cycle that no-ops reads as success);
  limit=True and 1.5 were accepted; "5" and None raised raw
  TypeError when a candidate existed.
- calibrate(bins=10**6) with one pair built 1,000,000 bin dicts
  and took 3.13s measured: cost is O(bins), not O(data), so one
  int is a resource blowup. pairs shape errors were inconsistent:
  "ab" and 3-tuples raised ValueError, 123/None/[None] raw
  TypeError, against the module convention (ingest_batch) of
  ValueError for bad input shapes.

## Premise attack

- Premise: a support floor of 1 still names a pattern.
  Counterexample measured above; associations already floors
  pattern support at 2, while generate_candidates floors at 1
  because it filters existing signals, not defines patterns.
  Fate: fallen; why_patterns min_support is a non-bool int >= 2.
- Premise: limit=0 is a legitimate "generate nothing".
  Counterexample: 0, -1 and NaN are indistinguishable silent
  no-ops; associations limit already floors at 1. Fate: fallen;
  limit is a non-bool int >= 1. Not calling is the way to
  generate nothing.
- Premise: unbounded bins is caller freedom. Counterexample:
  3.13s and 1,000,000 dicts for one pair; 1000 bins on [0,1] is
  0.001 granularity, beyond confidence precision. Fate: fallen;
  bins is capped at 1000. Sparse (populated-only) bin output
  would change the return contract and stays a residual.
- Premise: raw TypeError for malformed pairs is fine Python.
  Counterexample: same call raised ValueError or TypeError
  depending on shape. Fate: fallen; pairs shape errors raise
  ValueError, generator pairs still work.

## Change

- why_patterns: min_support = _valid_count(..., 2) at entry.
- generate_candidates: limit = _valid_count(..., 1) at entry.
- calibrate: bins must be a non-bool int in [1, 1000]; pairs
  iteration/unpacking errors raise ValueError with one message.
  Confidence and correct validation unchanged.
- Three new tests; module suite 21 tests. Full modules and
  starter suites pass (counts in CHANGELOG).

## Residuals, undecided

- calibrate({(0.9, True): 1}) is accepted: a dict iterates its
  tuple keys, technically satisfying "iterable of pairs".
  Explicit mapping refusal deferred (commander round-2); no
  silent wrong result, keys either are valid pairs or fail.
- Sparse calibration output (populated bins only) deferred to a
  schema-evolution cycle; the 1000 cap is the defensive bound.
- Alias/homoglyph identity evasion remains as recorded in
  docs/161-164. Inventory stays ~zero/unmeasured; proof 31 held.
