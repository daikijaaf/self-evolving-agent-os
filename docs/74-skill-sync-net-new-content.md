# Skill-sync requires net-new content (v1.77.0)

Gap chosen this cycle: the undecided premise left in docs/73,
"any `skills/` touch is sync". Dialectic (labeled thought data;
premise / counterargument / fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| Touching `skills/` is sync | A whitespace-only, blank-line, reindent, move-only or deletion-only skill diff passed as `synced` with zero new guidance | fell |
| Small skill diffs are gaming | Real synced commits add a whole guidance paragraph in 2 diff lines (blank + paragraph); 5 of 24 synced commits are <=3 lines | fell |
| A line-count threshold separates gaming from sync | It false-blocks the 2-line paragraph commits above | fell |
| Semantic relevance of the skill edit can be gated | No measured judge; dressing judgment as a gate repeats the docs/73 error | undecided, not built |
| Deletion-only skill correction is sync | It can be legitimate, but indistinguishable mechanically from deleting guidance to pass; it must use the waiver so the exception stays visible in waived_rate | fell as automatic sync, kept via waiver |
| Net-new stripped lines = substantive sync | Word edits and paragraph additions pass; whitespace/move/deletion do not; a meaningless new sentence still passes form | survived mechanically, quality undecided and visible |

Competition: A line-count threshold; B net-new stripped-content
check; C semantic relevance scoring. B won: A is falsified by
history, C is unmeasured judgment, B is mechanical and
backtestable against all commits.

## Change (modules/evolution_kernel.py, scripts/skill_sync_gate.py)

- `skill_sync_gate(..., skill_diff=...)`: when a diff is supplied,
  `synced` requires at least one added stripped line whose count
  exceeds its removed count (net-new content). Otherwise the
  verdict falls through to waiver/blocked.
- The CLI always passes the real diff: staged diff in hook mode,
  per-commit diff in `--last N` measure mode. Callers without diff
  access keep the filename-only verdict (`skill_diff=None`).

## Backtest (all history, anonymized aggregates only)

108 commits reclassified before/after: synced 24, blocked 56,
no_code 28, waived 0 in both; zero classifications changed. The
rolling last-50 accounted rate is unchanged at 46.15% (18/39
synced, 21 blocked, 0 waived; waiver creep 0%). Synthetic bypass
attempts: whitespace-only, blank-line, reindent, move-only and
deletion-only skill diffs now block; paragraph addition and word
edit still sync. Forward-only protection; the rate is not raised
by this change and >=90% is not claimed. Roughly 19 more
accounted code commits are still needed for >=90% accounted as
blocked commits leave the window (estimate).

Proof 31 held. Update, not Evolution: gate hygiene only.

Tests: 374 module + 295 starter pass (1 new net-new-content test).
