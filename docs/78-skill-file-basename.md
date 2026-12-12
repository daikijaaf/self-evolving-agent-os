# Skill-sync: exact SKILL.md basename, one predicate (v1.81.0)

Gap chosen this cycle: docs/77 claimed one definition, but the
skill-file predicate still existed in three copies (gate, legacy
check, CLI diff selection), and every copy used
`endswith("SKILL.md")`. Measured counterexample before the fix:
`skill_sync_gate(["modules/x.py", "docs/notSKILL.md"],
skill_diff="+new line")` returned `synced`. A lookalike filename
anywhere in the repo satisfied the sync obligation. Dialectic
(labeled thought data; premise / counterargument / fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| Endswith SKILL.md means a skill file | docs/notSKILL.md and docs/xSKILL.md both synced a code commit | fell |
| Only skills/ should count, drop SKILL.md elsewhere | Owner rule says skills/ or a SKILL.md; narrowing past the rule is not the gate's call | fell |
| Fix the gate only, leave CLI/check copies | That is the docs/77 two-definitions failure again; CLI diff selection would feed lookalike diffs to a strict gate | fell |
| Exact basename (SKILL.md or */SKILL.md) plus skills/ prefix is the rule as written | Root and nested SKILL.md still sync; lookalikes block; skills/skill.yaml still counts | survived |
| Semantic relevance of the skill edit can be gated | Still no measured judge (docs/73, docs/74) | undecided, not built |

Competition: A exact basename in gate only; B deduplicate the
predicate only; C both, one exported `is_skill_file` used by
gate, legacy check and CLI. C won: A leaves drift, B keeps the
lookalike hole, C is mechanical and testable.

## Change

`modules/evolution_kernel.py`: `is_skill_file(f)` (skills/
prefix, or exact SKILL.md basename) used by `skill_sync_gate`
and `skill_sync_check`; `scripts/skill_sync_gate.py` imports it
instead of reimplementing the predicate for diff selection.

## Backtest (all history, anonymized aggregates only)

112 commits on HEAD before this change, filename+diff gate:
synced 28 / blocked 56 / no_code 28 / waived 0. Lookalike
SKILL.md-suffix files in history: 0, so zero commits
reclassify; the rolling last-50 accounted rate is not raised
by this change and >=90% is not claimed. Waiver creep 0%.
The hole was real but unused, which is exactly when closing
it is cheap.

Proof 31 held. Update, not Evolution: gate hygiene only.
