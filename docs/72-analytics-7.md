# Analytics 7 patterns mapped to OS metrics (v1.75.0)

Seven generic analytics patterns, checked against what the OS
already measures. Verdict: five existed in some form; funnel and
clustering were missing as checks. Added to `modules/kpi_baseline.py`
(no new module): `funnel_check`, `cluster_check`, `derivative`,
`accumulation_check`. 6 new tests, 11 in file pass.

| Pattern | OS state before | Evidence |
|---|---|---|
| Aggregation | exists | media aggregates, label/thought stats, PILOT-METRICS counts |
| Experimentation | exists | E01/E02 pre-registered, rollback on criteria miss |
| Prediction | exists, weak | 220 predictions / 25 items; resolvable 0/100 earlier, non-circular below baseline |
| Clustering | **missing as check** | kinds/labels/topics counted, concentration never measured |
| Decision trees | exists as rules | authority tiers, reversibility routing; no learned tree, correctly |
| Accumulation | exists | append-only ledgers; monotonicity now checkable |
| Derivative | partial | deltas in reports, no shared helper |
| Funnel | **missing** | stage conversion/bottleneck never computed |

## Live aggregates (2026-12-12, anonymized counts only)

- Item funnel: 83 items -> 83 owner set -> 15 due set (18.1%)
  -> 4 definition-of-done -> 1 done. Overall 1.2%.
  Bottleneck is due-date setting, not execution.
- Label funnel: 468 proxy labels -> 60 human gold (12.8%)
  -> 26 proxy agreements (43.3%). Bottleneck is human labels.
- Kind clusters: question 44/83 (53.0% top share),
  effective clusters 2.49 of 5. The register is mostly questions.
- Label clusters: top share 31.0%, effective 4.73 of 6, healthy.
- Media topics: 147 categories / 179 items, top share 5.0%.
  Taxonomy far finer than data; most clusters must be singletons
  (exact singleton rate unmeasured in published aggregate).

## Rules kept

- Funnel growth between stages is a violation (stages not a nested
  cohort), never a conversion above 100%.
- Empty stage = unmeasured (None), never zero-filled.
- Clustering reported as concentration, not scored; singleton
  waste and one-bucket swallowing are both named.
- Derivative/accumulation helpers only; no dashboard, no new layer.

Proof 31 held. Update, not Evolution: measurement discipline only.
