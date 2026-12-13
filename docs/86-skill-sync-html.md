# Skill-sync: HTML is code (v1.89.0)

Gap chosen this cycle: `.js` has been code since docs/73, but
the HTML pages loading it staged as no_code. Measured: 18 HTML
files in the repo. One is the agent-ready web UI loading 5
gated `.js` files; 10 are the browser-lab demo site served by
`start_site_server` and navigated by the agent under test; 6
are test-fixture pages (good/bad EC pages, fixture site) whose
content defines what the tests prove; 1 is a results output.
Weakening a fixture or simplifying the demo site raises lab
pass rates silently, the docs/81/83 proof hole in HTML form.

Dialectic (labeled thought data; premise / counterargument /
fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| HTML is prose/data, not behavior | web/index.html loads 5 gated .js files; site pages are served and navigated; fixture pages define pass/fail | fell |
| All HTML is therefore code | results/optimization-pack/page-optimized.html is a generated output; gating regeneration manufactures waiver creep (docs/82) | fell |
| Path-scope to examples/ only | Every measured HTML file is under examples/, but a future UI/fixture page elsewhere is the same class; extension-minus-results matches the measured classes without a location premise | fell |
| .htm is the same class | No .htm file exists in the repo; unmeasured | undecided, not built |
| Nested example workflows are the same hole | GitHub executes only root .github/workflows; nested ones are standalone-lab templates, not enforcement here | undecided, not built |
| Semantic relevance of the skill edit can be gated | Still no measured judge (docs/73-85) | undecided, not built |

Competition: A leave as data (silent fixture/site weakening
stays); B all HTML is code (results output gated, waiver
creep); C .html is code except under a results/ segment
(17 measured surface/fixture files gated, 1 output untouched).
C won.

## Change

`modules/evolution_kernel.py`: `_is_code_file` returns True
for `.html` outside a `results/` segment. Test: new
`test_skill_sync_html_is_code`.

## Backtest (all history, anonymized aggregates only)

120 commits on HEAD before this change, filename-only
(conservative): synced 37, blocked 56, no_code 27, waived 0,
identical before and after; zero reclassified (the 2 commits
touching HTML also changed code and skills). Waiver creep 0%.
Rolling last-50 accounted rate is measured after this commit
by the gate CLI; >=90% is not claimed until measured.
Proof 31 held; degrees unchanged. No consultation with
another AI this cycle.
