# Skill-sync: requirements.txt is code (v1.87.0)

Gap chosen this cycle: docs/75 made deploy/build files code
because they decide what runs, when, and with what
dependencies, and pyproject.toml counted from the start.
Measured now: 4 requirements.txt files (autonomous-baseline,
browser-agent, multi-agent-langgraph, trading-research labs),
all pinned dependency lists; one states it exists so CI and
setup commands have a stable target. A pin-only change staged
as no_code (verified against the gate before this change),
while the same change in pyproject.toml blocked. Dialectic
(labeled thought data; premise / counterargument / fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| requirements.txt is data, not behavior | All 4 files pin versions (e.g. playwright==1.65.3); changing a pin changes what code runs, the docs/75 definition | fell |
| All .txt is therefore code | 39 .txt files are mostly corpus and results outputs; gating them manufactures waiver creep | fell |
| Scope to examples/ only, where the files are | A future starter/requirements.txt would reopen the hole silently; pyproject.toml is basename-scoped anywhere | fell |
| requirements-*.txt variants are the same class | Pattern also matches prose (requirements-notes.txt) and zero variant files exist in this repo | undecided, not built until measured |
| Semantic relevance of the skill edit can be gated | Still no measured judge (docs/73-83) | undecided, not built |

Competition: A leave as data (silent dependency change
stays); B all .txt is code (39 files, waiver creep on corpus
edits); C exact basename requirements.txt anywhere is code
(4 measured files, corpus/results untouched). C won.

## Change

`modules/evolution_kernel.py`: `_is_code_file` returns True
for exact basename `requirements.txt`. Test: new
`test_skill_sync_requirements_are_code`.

## Backtest (all history, anonymized aggregates only)

118 commits on HEAD before this change, filename-only
(conservative): synced 35, blocked 56, no_code 27, waived 0,
identical before and after; zero reclassified (the only
requirements.txt commit is the initial publish, already
synced). Waiver creep 0%. Rolling last-50 accounted rate is
measured after this commit by the gate CLI; >=90% is not
claimed until measured. Proof 31 held; degrees unchanged.
No consultation with another AI this cycle.
