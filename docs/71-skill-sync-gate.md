# Skill-sync gate: 44.7% -> >=90% accounted

Measured (docs/70): last 50 commits, 38 code commits, docs sync
38/38, skill sync 17/38 = 44.7% (Anthropic data PRs ~90%).
Re-measured at gate build: window shifted, 39 code, 17 synced
(43.6%), 22 blocked, 0 waived. Root cause: docs/ sync counted as
sync in the old check, so the skill layer silently lagged
(SKILL.md state was at v1.58 while code was at v1.73).

## Gate
- `skill_sync_gate(changed, message)` in modules/evolution_kernel.py:
  code (.py, non-test, non-examples) must touch skills/ or a
  SKILL.md (`synced`), or the commit message must carry
  `Skill-sync: none - <reason, >=10 chars>` (`waived`).
  Otherwise `blocked`. docs/ alone no longer passes.
- `scripts/skill_sync_gate.py --staged --message-file F`: hook mode.
- `.githooks/commit-msg`: install with
  `git config core.hooksPath .githooks` (local config; not shipped
  active, by git design).
- CI (.github/workflows/test.yml): fetch-depth 50, measure last 50
  and enforce the newest code commit. This is the binding gate
  where local hooks are absent.
- Skill backfill: SKILL.md updated v1.59-v1.73 in the gate commit,
  closing the content lag; history rates are not rewritten.

## When does the gap close?
- New commits: accounted (synced+waived) = 100% from the gate
  commit onward, enforced, not aspirational.
- Rolling last-50 >=90% accounted: needs ~20 new accounted code
  commits to push the 22 blocked out of the window. At the
  observed pace (50 commits/11.3h) that is hours; at one code
  commit per hourly cycle, about a day. Estimate, not a promise.
- Sync-only >=90% additionally requires waived <=10% sustained.
  Unmeasured until the gate has run; both rates are printed by
  `--last 50` so waiver creep is visible.
- Proof 31 held. Update, not Evolution.
