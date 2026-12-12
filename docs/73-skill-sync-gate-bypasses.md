# Skill-sync gate bypasses closed (v1.76.0)

Gap chosen this cycle: the gate built in docs/71 guarded code, but
its own definition of code and of a waiver had holes. Dialectic
(labeled thought data; premise / counterargument / fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| Code = `.py` files | Editing `.github/workflows/test.yml` or `.githooks/commit-msg` (the enforcement itself), `starter/install.sh`, `.pyw`, or uppercase `.PY` classified `no_code` and passed | fell |
| Waiver reason >=10 chars is a reason | `Skill-sync: none - a` + 9 spaces passed as waived with reason `a` | fell |
| Waiver text anywhere in the message is intent | A quoted example of the format inside prose self-waived | fell |
| `skill_sync_rate` counts what it is given | A `no_code` record was silently counted as blocked | fell |
| Any `skills/` touch is sync | Unrelated or README-only touch still counts; semantic relevance is not mechanically decidable here | undecided, kept (owner rule says skills/ or SKILL.md) |
| Waiver quality can be gated by form | 10 identical characters still pass form; quality stays visible via waived_rate, not faked by heuristics | undecided, kept visible |

Competition: A waiver-parse fix only; B A + enforcement files as
code; C semantic skill/code relevance scoring. B won: A leaves the
gate guarding everything except itself; C is unmeasured judgment
dressed as a gate. B is mechanical and backtestable.

## Change (modules/evolution_kernel.py, no new module)

- `_is_code_file`: `.py/.pyw/.js/.sh` case-insensitive, plus
  `.githooks/*` and `.github/workflows/*.yml|yaml`; examples and
  tests still excluded.
- Waiver must be its own line; reason needs >=10 non-whitespace
  characters.
- `skill_sync_rate` excludes `no_code`, returns `waived_rate`
  (waiver creep is now a printed number, target <=10%), rates
  `None` at zero code commits (unmeasured, not zero).

## Backtest (all history, anonymized aggregates only)

107 commits reclassified before/after: synced 23, blocked 56,
no_code 28, waived 0 in both. Zero historical classifications
changed, so the rolling last-50 rate is unchanged at 43.59%
(17/39 synced, 22 blocked, 0 waived; waiver creep 0%). The fix is
forward-only protection; it does not raise the rate and the rate
is not claimed closed. ~20 more accounted code commits still
needed for >=90% accounted (estimate, docs/71).

Tests: 373 module + 295 starter pass (1 new bypass test).
Proof 31 held. Update, not Evolution: gate hygiene only.
