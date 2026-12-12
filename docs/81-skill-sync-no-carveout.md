# Skill-sync: no examples/tests carve-out (v1.84.0)

Gap chosen this cycle: docs/80 left the examples/tests
exclusion undecided. `_is_code_file` returned False for every
path under `examples/` or containing `/tests/`, so changing
example-lab behavior, or weakening/deleting a test, staged as
no_code and passed with neither skill sync nor waiver. The
carve-out was a constructed premise in the gate's first
version, not part of the owner rule (every code commit syncs
skills/ or a SKILL.md, or carries an explicit waiver).
Dialectic (labeled thought data; premise / counterargument /
fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| Examples/tests are not code | 139 tracked example code files (.py/.js/.sh) across 7 labs, 5 labs run in CI; 93 tracked test .py files are the proof surface itself | fell |
| Expanding the code definition inflates the denominator and invites waiver creep | Backtest all 115 HEAD commits, filename-only: exactly 1 reclassified (initial publish, no_code -> synced); blocked 56 unchanged; test/example-only commits outside the initial publish: 0 | fell |
| A test-only fix needs no accounting | Counterexample: deleting or weakening a failing test lowers proof silently; a genuine flaky-test fix has the waiver path, counted in waived_rate where creep is visible | fell |
| Everything under examples/tests is therefore code | Example READMEs, test fixture HTML, and nested `examples/x/.github/workflows/` (GitHub never runs it) stay no_code: the extension/path rules below the carve-out still apply everywhere | fell |
| Eval-set JSON is the same hole | `starter/eval/*-set.json` / holdout inputs define proof, but `*-results.json` are outputs; the set/results line is not yet measured | undecided, not built |
| Semantic relevance of the skill edit can be gated | Still no measured judge (docs/73, docs/74, docs/78) | undecided, not built |

Competition: A keep the carve-out (silent test/example bypass
stays); B delete the blanket exclusion and let the existing
extension/path rules apply everywhere (one definition, smallest
change); C a separate test/example status with its own rate
(new denominator, more complexity, and the owner rule is
binary). B won.

## Change

`modules/evolution_kernel.py`: the two-line blanket exclusion
in `_is_code_file` is deleted. Example-lab code, example
pyproject/Dockerfile, and test code are now code; non-code
under those trees stays no_code. Tests: new
`test_skill_sync_no_examples_tests_carveout`, and the docs/75
deploy test now expects example deploy files blocked.

## Backtest (all history, anonymized aggregates only)

115 commits on HEAD before this change, filename-only
(conservative: net-new skill content can only downgrade
synced): synced 31 -> 32, blocked 56 -> 56, no_code 28 -> 27,
waived 0. The single reclassification is the initial publish.
Rolling last-50 is outside that commit, so accounted stays
57.50% (23/40) before this commit; >=90% is not claimed and
needs roughly 13 more accounted code commits (estimate).
Waiver creep 0%. Proof 31 held; degrees unchanged. No
consultation with another AI this cycle.
