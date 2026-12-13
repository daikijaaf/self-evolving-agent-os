# Skill-sync: demo answer key is code (v1.88.0)

Gap chosen this cycle: docs/76 kept demo JSON as data, and
docs/82/83 later made eval/gold answer keys code because
softening them raises scores silently. Measured now: the same
hole remained in the starter itself. `starter/chief/cli.py`
loads `starter/demo/expected.json` titles and passes them as
`expected_titles` to demo metrics, so editing the key alone
staged as no_code (verified against the gate before this
change) while editing an example-lab gold file blocked.
Dialectic (labeled thought data; premise / counterargument /
fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| Demo JSON is data, not proof (docs/76) | expected.json is consumed by cli.py as the scoring key for demo extraction; it is an answer key, not an input | fell |
| All starter/demo JSON is therefore code | chat.json is the input fixture; docs/83 keeps model/demo inputs no_code so routine data edits do not manufacture waiver creep | fell |
| Basename expected.json anywhere is code | A results or prose file with that basename elsewhere is an output, not a key; only one measured key exists | fell |
| starter/training/config.json is the same class | No code reads it (grep over starter/training and starter/chief: zero hits); it is documentation until a consumer exists | undecided, not built until measured |
| Semantic relevance of the skill edit can be gated | Still no measured judge (docs/73-84) | undecided, not built |

Competition: A leave as data (silent demo-score softening
stays); B all starter/demo JSON is code (input fixture gated,
waiver creep); C exact path starter/demo/expected.json is code
(1 measured key, inputs untouched). C won.

## Change

`modules/evolution_kernel.py`: `_is_code_file` returns True
for exact path `starter/demo/expected.json`. Test: new
`test_skill_sync_demo_expected_is_code`.

## Backtest (all history, anonymized aggregates only)

119 commits on HEAD before this change, filename-only
(conservative): synced 36, blocked 56, no_code 27, waived 0,
identical before and after; zero reclassified (the only
expected.json commit also changed code and skills). Waiver
creep 0%. Rolling last-50 accounted rate is measured after
this commit by the gate CLI; >=90% is not claimed until
measured. Proof 31 held; degrees unchanged. No consultation
with another AI this cycle.
