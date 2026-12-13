# Inventory identity integrity (v1.112.0)

Cycle accounting: constant user (P00). Proof hole named: integral
inventory counting validity (docs/87/92), a different parent from
the extractor run capped in docs/107 and judge agreement in
docs/108. Inventory is approximately zero and unmeasured; when the
first real third-party applications are recorded, the count must
not be inflatable by file shape. Inventory units added: 0. Owner
minutes requested: 0 (no queue addition). Degrees held: soul 81,
vessel 90, proof 31. Update, not Evolution. No consultation with
another AI this cycle.

## Measured before

classify_application returned "inventory" on all eight degenerate
shapes, run directly: author_family missing (independence
uncheckable), judgment_id missing (unattributable), applier
"Claude" vs author "claude" and "claude " (same-family evasion by
case/whitespace), applier "Owner" (owner check evaded by case),
verifier " owner" (owner verifying own system), verifier "GPT"
vs applier "gpt" (circular verification by case), applied
situation " a " vs origin "A" (origin replayed as new situation).
ledger_summary counted the identical row twice as 2 inventory
units and summed owner_minutes=-500 as measured owner time.

Falsifier pre-registered: any of the eight still returning
"inventory", or the duplicate row still counting 2, means
rollback.

## Dialectic and premise attack

- Thesis: family names are controlled vocabulary written by the
  ledger keeper; exact strings suffice. Antithesis: the first
  real entries will be hand-written under time pressure, and a
  count that a capital letter can double is not a measurement.
  Synthesis: canonical strip+casefold identity, required
  judgment/author names, duplicate-unit dedupe.
- Premise: dedupe by (judgment, applier, situation) undercounts
  genuine repeat applications. Attack: the unit is one judgment
  applied correctly in a new situation; the same situation again
  is the same observation replayed, while a different situation
  still counts (tested). Fate: fallen for this key; repeat-in-
  same-situation value stays undecided, not counted.
- Premise: refusing unnamed author rejects real entries. Checked:
  no in-repo producer writes applications yet (grep: tests only),
  so no real entry is rejected; unnamed means independence cannot
  be checked, which is the definition's core. Fate: survived.
- Premise: this measures inventory. Fate: fallen. It only stops
  shape-based inflation; observed third-party application remains
  zero/unmeasured and the unit stays constructed, owner
  confirmation pending. Alias families ("claude-opus" vs
  "claude") still evade; identity registry stays undecided.

## Competition idea

Require registered family ids from the observer registry
(docs/91) instead of free strings, scored against breaking
hand-written entries; run when the first real application is
recorded, not by structure alone.

## Implemented

Canonical identity comparisons; judgment_id and author_family
required; verifier cannot be owner; ledger dedupes identical
observed units (duplicate_units reported) and treats negative or
non-numeric minutes as unmeasured (invalid_minutes reported).
Backtest: existing GOOD fixture and summary shapes unchanged.
