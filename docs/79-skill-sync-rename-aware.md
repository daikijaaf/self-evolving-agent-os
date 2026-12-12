# Skill-sync: rename-aware enumeration (v1.82.0)

Gap chosen this cycle: the gate logic was strict, but the CLI's
file enumeration was not. Measured counterexamples in a scratch
repo before the fix: (1) staging `git mv modules/foo.py
modules/foo.txt` listed only `modules/foo.txt` under
`diff --cached --name-only`, so deleting code by rename passed
as no_code; (2) moving `docs/notes.md` to `skills/notes.md`
beside a code change synced, because the CLI diffed with only
skill paths as pathspec, excluding the rename source, so git
reported the moved file as a full addition and docs/74's
move-only rule never saw a move; (3) `diff-tree` shows no files
for merge commits and, without `--root`, none for the root
commit (539 files here), so conflict-resolution code in a merge
was invisible to measurement. Dialectic (labeled thought data;
premise / counterargument / fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| --name-only lists the changed files | Rename-out staged as only the new .txt name; code deletion invisible | fell |
| Skill-pathspec diff is the skill diff | Pathspec excludes rename source; move reported as full addition, synced | fell |
| diff-tree covers every commit | Merge commit: empty; root commit: empty without --root | fell |
| --no-renames everywhere fixes it | Skill rename-in then diffs as full addition again; reopens (2) | fell |
| Name-status -M, both paths, skill sections from full -M diff | Rename-out blocks, move-in blocks, real skill edit still syncs (tests) | survived |
| Paths with spaces/quoting parse exactly | b/ split and git quoting can misread exotic paths; rename-to line is exact, plain edits are not | undecided, not built |

Competition: A --no-renames (simple, reopens move-in); B leave
(no merges in history yet, renames rare); C rename-aware
enumeration in both modes plus first-parent merge diff and
--root. C won: B leaves a live staged bypass, A trades one hole
for another, C is mechanical and pinned by tests.

## Change

`modules/evolution_kernel.py`: `parse_name_status` (both paths
of rename/copy rows) and `skill_diff_sections` (skill-target
sections of a full -M diff). `scripts/skill_sync_gate.py` uses
them in staged and measure modes; merges diff against the first
parent, root uses `--root`. One enumeration definition, same as
docs/77/78 one-definition line.

## Backtest (all history, anonymized aggregates only)

113 commits on HEAD before this change, old vs new enumeration:
synced 29 / blocked 56 / no_code 28 / waived 0 both ways, zero
reclassified (the root commit's files are examples/tests/docs,
still no_code; no merges exist yet). Rolling last-50 accounted
unchanged at 57.50% (23/40) before this commit; >=90% is not
claimed and needs roughly 14 more accounted code commits
(estimate). Waiver creep 0%. The holes were real but unused,
which is exactly when closing them is cheap. Proof 31 held;
degrees unchanged.
