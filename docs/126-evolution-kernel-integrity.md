# Evolution-kernel non-adopt integrity (v1.129.0)

Constant served: user (P00). Proof hole named: the kernel's
own independence/improvement claims outside adopt(); adopt()
was hardened in docs/112, the surrounding surfaces were not.
Classification: Update, not Evolution; gate hardening is
detached accumulation (docs/87/88), not phase-one progress.
Inventory increment: none observed. Owner time this cycle:
0 minutes; no queue addition.

## Premise attack
- Premise: pick_judge/answer_gate return an independent
  family. Counterexample measured 2026-12-14: adapter family
  " Claude " was picked as judge for author "claude", and
  critic " Claude " read critic_independent=True; adopt()'s
  strip/casefold also passed fullwidth respelling. Fate:
  fallen.
- Premise: benchmark_compare reports improvement honestly.
  Counterexample: after=inf claimed improved; a metric
  present in before and absent in after was silently dropped,
  so regression by omission read as all-improved. Fate:
  fallen.
- Premise: rollback restores the snapshotted state.
  Counterexample: snapshot aliased live state (mutating the
  original rewrote the snapshot under the old hash), and a
  forged {"state":..., "hash":"deadbeef"} restored arbitrary
  state. Fate: fallen.
- Premise: recorded weights/labels/approvals mean what they
  say. Counterexamples: future ts amplified memory weight
  above its recorded value, NaN weight poisoned the kept set,
  predicted="no" counted as a false positive,
  owner_approved="no" read approved, prediction horizon True
  was admissible and "3" crashed, stale_doc_cap(NaN) returned
  a NaN cap and base=2.0 claimed 200%. Fate: fallen.
- Premise: hardening this raises proof. Counter: no new
  human labels or unknown-task measurements exist; degree
  inputs unchanged. Fate: fallen; proof 31 held. Alias
  families ("claude-2") still evade canonical identity:
  undecided, as in docs/112. route_action arg-level risk
  (a "read" tool with destructive args) is schema-owner
  territory, unchanged and undecided here.

## Fix
One canonical family identity (NFKC, format-char strip,
casefold) shared by adopt, pick_judge and answer_gate;
unnamed author proves no independence. benchmark_compare
reports invalid/missing metrics unmeasured over the union of
keys. snapshot deep-copies; rollback verifies the hash
against the state and refuses mismatch. Finite non-bool
guards in memory_hygiene (future age clamps to 0, no
amplification), classify_ja_errors (exact bools),
prediction_admissible, stale_doc_cap (invalid is None, base
in [0,1]). Whitespace provenance/clarify values no longer
pass answer_gate; bare-string red_flags/sources are one item,
not characters. correction_item approves only on exact True.

## Backtest (all-logs definition, anonymized aggregates)
Degenerate probe set re-run after fix: all shapes refused or
unmeasured; normal paths unchanged (judge pick, answer route,
cap 0.80 at 15 days, benchmark improvement, rollback restore).
Full module suite result recorded in CHANGELOG. Degrees held
soul 81 / vessel 90 / proof 31.

## Competition idea (not run)
Same degenerate probe set against a second-family agent
framework's judge-selection and rollback paths, scored
blind; disagreement shapes become new probe cases. Cost: one
cycle; owner time: zero unless a shape disagrees on what
counts as independent.
