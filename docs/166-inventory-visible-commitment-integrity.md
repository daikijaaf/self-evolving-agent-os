# Inventory visible-commitment integrity (v1.168.0)

Constant: user P00. Proof hole: the integral-inventory accounting
itself (modules/inventory.py, docs/87/88/92/95/96/97, last
hardened docs/136) accepted invisible text as a named, measured,
closed commitment. Detached gate hardening (docs/87/88), not
phase progress: inventory stays ~zero/unmeasured, proof 31 held,
soul 81 / vessel 90 held. Owner minutes 0, no queue addition.
Update, not Evolution: no unknown-task improvement measured.

## Measured before

- cycle_accounting with proof_hole, proof_measurement and
  proof_falsifier each only ZWSP/BOM/space returned "accounted",
  problems []: invisible naming exempted empty spin (docs/96
  defeated by its own field).
- closure_audit of that cycle with measurement_result only ZWSP
  returned "closed" (docs/97 defeated).
- proof_measurement=123 and proof_falsifier=True accounted via
  str() coercion in the check.
- queue why_owner of only ZWSP accounted: owner-time pricing
  passed by invisible text.
- history_backtest({"proof measured": 1, ...}) iterated dict
  keys as subjects and counted commits; ledger_summary and
  cycle_governor history already refuse mappings as batches.
- ledger_summary two rows owner_minutes=1e308 each returned
  owner_minutes_total=inf: finite rows, infinite claimed
  measurement.

Falsifier: any shape above still accounts/closes/counts, or a
normal shape changes, and the change rolls back. Normal shapes
verified unchanged: visible hole/measurement/falsifier accounts,
visible result closes, visible why_owner accounts, list subjects
count, 60+30 minutes total 90, and visible text containing ZWNJ
still names a hole.

## Premise attack

- Premise: strip()-blank is blank. Counterexample measured
  above; strip does not remove Cf. Fate: fallen. Blankness is
  visible blankness, decided by _canon (NFKC + Cf-strip +
  casefold) used as a predicate only; stored/returned text is
  never mutated, so the round-trip objection to reusing _canon
  does not apply.
- Premise: str() coercion of measurement/falsifier is tolerant
  input handling. Counterexample: True became the falsifier
  "True", 123 a measurement; parent modules already refuse
  non-string text instead of manufacturing it (docs/164).
  Fate: fallen; _canon returns "" for non-strings, one check.
- Premise: dict-as-subjects is caller flexibility.
  Counterexample: keys silently became commit subjects with
  bounds computed over them. Fate: fallen; mapping is not a
  batch, read as no subjects (unmeasured), matching this
  function's existing str/bytes/non-iterable handling.
- Premise: finite rows guarantee a finite total.
  Counterexample: 1e308 + 1e308 = inf. Fate: fallen; a
  non-finite total is unmeasured (None, docs/91), never claimed.
  Raising was rejected: ledger_summary counts malformed rows
  instead of crashing the summary (docs/136).
- Premise: hardening the accounting raises proof. Fate: fallen;
  same-family gate work, proof 31 held.

Competition: new _visible helper (docs/160 precedent) vs _canon
predicate vs inline Cf-strip per field. _canon predicate won:
one existing definition of identity/blankness in this module,
no second blankness definition to drift; inline duplication
lost on divergence risk. Commander consultation: Claude
(claude-opus-4-5-20251101, Anthropic API) ran 1 round; its spec
failed execution verification against existing contracts
(invented status/function names, raise where this module counts)
and was not executed as written; the measured shapes and
existing conventions decided the implemented form.

## Change

- cycle_accounting: hole, measurement, falsifier and why_owner
  must have visible text (_canon non-empty); non-strings fail
  the same check.
- closure_audit: measurement_result must have visible text,
  else unclosed_unmeasured.
- history_backtest: dict subjects read as no subjects.
- ledger_summary: owner/saved minutes totals are None when the
  sum is non-finite (_finite_total).
- Two new tests; module suite 33 tests. Full modules (636,
  incl. untracked somatic test, not committed) and starter
  (305) suites pass.

## Residuals, undecided

- A single owner_minutes=1e308 still totals finite and is
  claimed; no plausibility cap is defined, and inventing one
  is a constructed threshold for a later cycle.
- Alias/homoglyph identity evasion remains as recorded in
  docs/131/136. ZWNJ/ZWJ inside visible text stays meaningful.
