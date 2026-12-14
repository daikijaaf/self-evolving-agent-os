# 136 Inventory malformed-row integrity (v1.139.0)

Constant: user P00 (owner time is the cost; a crashed accounting
summary forces manual re-derivation). Proof hole: malformed
records in real logs crash inventory accounting, so detached
share and owner minutes become unmeasurable exactly when the
data is messy. Measurement: adversarial shape probes against
modules/inventory.py. Falsifier: any probe still crashes, or a
normal-shape result changes.

## Premise attack (measured 2026-12-15 08:29 JST cycle)

Premises attacked: (1) classify_application handling non-dict
entries means the ledger is shape-safe — fallen: ledger_summary
crashed with AttributeError on ["x", 42, None], losing every
other row's accounting. (2) Missing history is handled —
fallen: cycle_governor(prior_audits=None) and
(prior_statuses=None) raised TypeError. (3) Backtest subjects
are strings — fallen: history_backtest([42]) crashed, and
history_backtest(None) crashed. (4) Closure audit tolerates
absent records — fallen: closure_audit("x") and
outcome="done" crashed. Counterexample kept: constant casing
("User") stays detached by design; canonicalization applies to
identity, not to the constant names Jeff fixed.

## Fix

Non-dict ledger rows count as detached and are skipped for
minutes; missing/non-iterable governor history reads as empty
(neither blocks nor allows); non-string subjects read
unclassified_unmeasured, never silently detached; non-record
proposal/outcome read not_auditable / unclosed_unmeasured.
Normal shapes unchanged (31 inventory tests pass, unittest).

## Fate

Inventory unit remains constructed, owner confirmation pending;
inventory still near zero, accumulation unmeasured. Degrees
held soul 81 / vessel 90 / proof 31. Update, not Evolution:
no unknown-task improvement measured. Skill-sync last-50
measured 39/39 synced, 0 waived, 0 blocked (gate exit 0)
before this commit.
