# Skill-sync: deploy/build files are code (v1.78.0)

Gap chosen this cycle: the gate's definition of "code" covered
source and enforcement files (docs/73) but not the files that
decide what runs, when, and with what dependencies. A commit
touching only `starter/deploy/chief.timer`, a compose file, a
Dockerfile or `starter/pyproject.toml` classified as `no_code`
and needed neither skill sync nor a waiver. Dialectic (labeled
thought data; premise / counterargument / fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| Code = source extensions | Timer/compose/Dockerfile/pyproject-only commits change runtime behavior and schedule with zero gate accounting | fell |
| All config is code | Eval/result JSON and templates are data; extension-wide `.json`/`.yml` would false-block data commits and feed waiver creep | fell |
| Deploy README is deploy code | It is documentation; counting it would let a docs edit trigger, and satisfy nothing | fell, excluded |
| Examples' deploy files are vessel code | Existing gate decision (docs/73) excludes `examples/`; no evidence this cycle to reverse it | survived for now |
| Runtime JSON config (`starter/config/`, dependabot) is code | Plausibly behavior, but data-vs-config line is not yet measured; bundling it in unmeasured repeats the docs/73 error | undecided, not built |
| Name/path-scoped deploy set separates behavior from data | Backtest below: zero historical reclassification, synthetic deploy-only commits now block | survived mechanically |

Competition: A extension-wide config-as-code; B name/path-scoped
deploy/build set; C semantic behavior judgment. B won: A
false-blocks measured data files, C is unmeasured judgment, B is
mechanical and backtestable against all commits.

## Change (modules/evolution_kernel.py)

`_is_code_file` now also counts, outside `examples/` and tests:
`Dockerfile`/`Dockerfile.*`, `Makefile`, `pyproject.toml`,
`crontab`/`crontab.example`, `docker-compose.yml|yaml`,
`compose.yml|yaml`, `*.service`, `*.timer`, `*.plist`, and
non-Markdown files under `starter/deploy/`.

## Backtest (all history, anonymized aggregates only)

109 commits reclassified before/after: synced 25, blocked 56,
no_code 28, waived 0 in both; zero classifications changed (the
2 historical deploy-touching commits already carried source
changes). Rolling last-50 accounted rate unchanged at 48.72%
(19/39 synced, 20 blocked, 0 waived; waiver creep 0%). Synthetic
attempts: timer-only, pyproject-only and compose-only commits
now block; deploy-README-only and result-JSON-only stay
`no_code`. Forward-only protection; the rate is not raised by
this change and >=90% is not claimed. Roughly 18 more accounted
code commits are still needed for >=90% accounted as blocked
commits leave the window (estimate).

Proof 31 held. Update, not Evolution: gate hygiene only.
