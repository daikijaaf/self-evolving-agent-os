# Skill-sync: exact paths (v1.83.0)

Gap chosen this cycle: docs/79 left exotic-path quoting
undecided. Measured in a scratch repo: staging a code file with
a Japanese filename lists it C-quoted under plain
`--name-status` (`"modules/\346\227\245....py"`); the trailing
quote defeats the extension check in `_is_code_file`, so the
commit staged as no_code and passed. The same quoting hid
non-ASCII skill paths from `skill_diff_sections` target
matching. Dialectic (labeled thought data; premise /
counterargument / fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| name-status paths are literal | Non-ASCII path C-quoted; `.py"` fails endswith; code staged as no_code | fell |
| core.quotepath=false alone fixes it | Fixes non-ASCII and spaces; a quote in the filename is still C-quoted | fell |
| -z alone fixes it | name-status becomes exact, but diff headers still quote non-ASCII skill paths | fell |
| -z name-status + quotepath=false on diff | Japanese code blocks staged (CLI, exit 1); Japanese skill edit syncs (test) | survived |
| Examples/tests exclusions are the bigger hole | Backtest: 1 examples-code-only and 1 test-only commit in 114, the initial publish; expanding the code definition inflates the denominator and invites waiver creep | undecided, not built |
| Training config is runtime config | No code reads starter/training/config.json (grep: only a hardcoded human_weight); changing it changes no execution | fell |

Competition: A quotepath=false only (small, quote-in-name still
bypasses); B -z only (skill-section matching still blind); C
both, with the old tab parser deleted rather than kept as a
second definition. C won.

## Change

`modules/evolution_kernel.py`: `parse_name_status` replaced by
`parse_name_status_z` (status token, one path, two for
rename/copy). `scripts/skill_sync_gate.py`: all git calls run
with `-c core.quotepath=false`; name-status calls add `-z` in
staged and measure modes.

## Backtest (all history, anonymized aggregates only)

114 commits on HEAD before this change: quoted paths 0,
non-ASCII paths 0, so zero reclassified; the hole was real but
unused, which is when closing it is cheap. Rolling last-50
accounted 57.50% (23/40) before this commit; >=90% is not
claimed and needs roughly 13 more accounted code commits
(estimate). Waiver creep 0%. Proof 31 held; degrees unchanged.
