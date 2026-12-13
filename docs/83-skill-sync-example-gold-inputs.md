# Skill-sync: example-lab gold inputs are code (v1.86.0)

Gap chosen this cycle: docs/82 left example-lab eval inputs
undecided because gold/question naming was unmeasured across
labs. Measured now: 13 JSON/CSV files under example
data/eval/gold paths; 5 define expected answers (rag-eval-lab
eval/questions.json, data/gold_chunks.json,
data/gold_paragraphs.json; user-spend-model-lab data/gold.json;
multi-agent-langgraph-lab gold/required_items.json), consumed
by lab evaluators/tests. Editing only one staged as no_code,
so softening gold raised lab scores with neither skill sync
nor waiver: the docs/82 hole, one directory over. Dialectic
(labeled thought data; premise / counterargument / fate):

| Premise | Counterexample (measured) | Fate |
|---|---|---|
| Example gold is demo data, not proof | 3 labs score against these 5 files (evaluate.py, test_gold.py, spend verify); deleting hard questions raises Recall/MRR exactly as deleting heldout cases does (docs/82) | fell |
| All 13 example data files are therefore code | 8 are model/demo inputs (coefficients, anchors, headlines, prices, public reference); gating routine data edits manufactures waiver creep, the docs/82 results error | fell |
| Path segments alone (eval/, gold/) are the right scope | Misses data/gold_*.json and data/gold.json, 3 of the 5 measured proof files | fell |
| Gold naming will cover future labs | A future proof file with a new name reopens the hole silently; naming is measured in 3 labs today, not guaranteed | undecided, visible waiver path remains |
| Result tampering (156 example results JSON) is the same hole | Same as docs/82: hand edit indistinguishable from regeneration by filename; no measured judge | undecided, not built |
| Semantic relevance of the skill edit can be gated | Still no measured judge (docs/73-82) | undecided, not built |

Competition: A leave as data (silent proof weakening stays);
B all example data/eval/gold JSON/CSV is code (13 files,
waiver creep on demo-data edits); C examples/ JSON/JSONL under
eval/ or gold/, or basename starting gold, is code (5 measured
files, results and model inputs untouched). C won.

## Change

`modules/evolution_kernel.py`: `_is_code_file` returns True
for that scope. Test: new
`test_skill_sync_example_gold_inputs_are_code`; the docs/82
test's questions.json no_code assertion moves to a results
file, since questions.json is now code by design.

## Backtest (all history, anonymized aggregates only)

117 commits on HEAD before this change, filename-only
(conservative): synced 33, blocked 56, no_code 28, waived 0,
identical before and after; zero reclassified (every gold
commit also touched code). Waiver creep 0%. Rolling last-50
accounted rate is measured after this commit by the gate CLI;
>=90% is not claimed until measured. Proof 31 held; degrees
unchanged. No consultation with another AI this cycle.
