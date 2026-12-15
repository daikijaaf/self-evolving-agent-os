# 137 Premise-gate snapshot integrity (v1.140.0)

Constant: user P00 (a gate that silently passes spends owner
trust and owner time re-checking by hand). Proof hole: premise
gate construction/mutation validity, different parent from
config spelling (docs/116). Measurement: adversarial shape
probes against modules/premise_gate.py. Falsifier: any probe
still passes/downgrades, or a normal-shape verdict changes.

## Premise attack (measured 2026-12-15 09:29 JST cycle)

Premises attacked: (1) A constructed gate enforces its premises
— fallen: PremiseGate([]) passed "wire the money"; an empty
gate is a failed measurement reading as pass. (2) Severity is
fixed at construction (docs/116) — fallen: severity was read
live from the Premise while patterns were cached, so mutating
p.severity reject->flag after gate construction downgraded the
verdict and assert_passes let it through; an inconsistent
half-snapshot. (3) Duplicate keys are refused — fallen for
identity: fullwidth and zero-width respellings of a key were
accepted (canonicalization was casefold only, unlike matching).
(4) check() input is text — fallen: check(None/0/False/[]/{})
all read "pass", unmeasured as pass. Counterexample kept:
empty string still passes (no text, no violation) and bytes
still decode; negation handling unchanged. Paraphrase evasion
survives undecided: tripwire, not semantics, as documented.

## Fix

Gate snapshots key/statement/severity/patterns at construction
(re-validating current field values, so a Premise mutated before
gate construction cannot smuggle blank fields); empty or
non-Premise premise lists raise ValueError; keys canonicalize
through NFKC + format-strip + casefold; check() raises
TypeError on non-text. Normal shapes unchanged (525 module
tests pass, unittest, incl. untracked somatic test).

## Fate

Inventory increment 0 observed; inventory unit still
constructed, owner confirmation pending; accumulation
unmeasured. Owner minutes 0, no queue. Degrees held soul 81 /
vessel 90 / proof 31. Update, not Evolution: no unknown-task
improvement measured. Skill-sync last-50 measured 39/39
synced, 0 waived, 0 blocked (gate exit 0) before this commit.
