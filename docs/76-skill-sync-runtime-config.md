# Skill-sync: runtime config is code (v1.79.0)

Gap chosen this cycle: docs/75 left "runtime JSON config
(`starter/config/`, dependabot) is code" undecided. A commit
touching only `starter/config/schedule.json` (job cadence and
action, consumed by run-due/scheduler) or
`.github/dependabot.yml` (automation cadence) classified as
`no_code` and needed neither skill sync nor a waiver, although
changing cadence 0.25h to 24h changes behavior with no source
edit. Dialectic (labeled thought data; premise /
counterargument / fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| Config JSON/YAML is data | schedule.json fields drive when jobs run and what they do; it is read by the scheduler, not displayed | fell |
| All JSON/YAML is code | eval/demo/result JSON and templates are data; extension-wide rules false-block them and feed waiver creep | fell |
| Dependabot config is mere metadata | It sets automation cadence for dependency PRs; same class as the CI workflow already gated in docs/73 | fell |
| Training config is runtime config | `starter/training/config.json` parameterises an offline training run, not the running vessel; no measured bypass yet | undecided, not built |
| Path-scoped runtime-config set separates behavior from data | Backtest below: zero historical reclassification, synthetic config-only commits now block | survived mechanically |

Competition: A extension-wide JSON/YAML-as-code; B path-scoped
runtime-config set; C leave undecided. B won: A false-blocks
measured data files, C keeps a known behavior-change bypass
open, B is mechanical and backtestable against all commits.

## Change (modules/evolution_kernel.py)

`_is_code_file` now also counts, outside `examples/` and tests:
non-Markdown files under `starter/config/`, and
`.github/dependabot.yml|yaml`.

## Backtest (all history, anonymized aggregates only)

110 commits reclassified before/after: synced 26, blocked 56,
no_code 28, waived 0 in both; zero classifications changed (the
3 historical config-touching commits already carried source
changes). Rolling last-50 accounted rate unchanged at 51.28%
(20/39 synced, 19 blocked, 0 waived; waiver creep 0%).
Synthetic attempts: schedule.json-only and dependabot-only
commits now block; eval-result JSON, demo JSON, role-manifest
template and config README stay `no_code`. Forward-only
protection; the rate is not raised by this change and >=90% is
not claimed. Roughly 17 more accounted code commits are still
needed for >=90% accounted as blocked commits leave the window
(estimate).

Proof 31 held. Update, not Evolution: gate hygiene only.
