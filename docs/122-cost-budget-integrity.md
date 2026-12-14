# Cost/budget integrity (v1.125.0)

Constant: user P00. Proof hole: the cost layer's hard budget caps
(the spending governor) could be inverted by invalid measurement,
a different parent from decision safety (docs/121) and chain
owner-boundary (docs/120). Inventory increment 0; owner minutes 0.

## Measured before

- `BudgetBook.authorize` allowed NaN estimate, NaN global/role cap
  (10^9 tokens "within_caps"); `record(tokens=NaN)` poisoned the
  book so every later authorize allowed. Negative cap denied, so
  only the unmeasured shape inverted.
- `burn_assessment` with NaN spent or NaN budget returned level
  "normal" (frontier allowed); inf budget projected exhaustion inf.
- `escalation(verified="no")` accepted; `disagrees="no"` escalated.
- Judge routing: family " Claude " evaded same-family exclusion;
  `available="no"` was eligible. NaN price, NaN token estimate,
  NaN cache TTL (immortal entry), `success="no"` counted success
  rate 1.0.

## Dialectic

- Premise "callers pass sane numbers": fell. NaN is a failed
  measurement; in a hard cap it must never read as headroom
  (recurrence of docs/112/114/121 in a new parent).
- Premise "raise breaks adapters": survived in-repo; backtest shows
  no caller of cost.py outside its tests, so raising is safe here
  (unlike the authority verdict, docs/121, where safest-verdict won).
- Premise "this makes spending safe": fell. Caps bind only callers
  who ask and report actuals; real provider spend, price accuracy
  and estimate quality stay unmeasured. Alias families undecided.

## Change

Finite non-bool numeric guards (`_finite`/`_nonneg`/`_positive`/
`_unit`) at every cost entry point: prices, estimates, complexity,
escalation, cache TTL/tokens_saved, batch caps/items, cadence,
budget caps/authorize/record, judge quality/latency/quota,
compression, outcome ledger, burn/throttle. Exact-bool flags:
verified non-True/non-None escalates, disagrees only on True,
available/success must be bool, reserve only on True. Judge family
identity canonicalizes strip+casefold. Bare-string cache tag is one
tag. Normal paths unchanged (40 pre-existing tests pass).

Falsifier: any measured shape still allowing/accepting/normal, or a
normal within-cap authorize newly denied, rolls this back.
Update, not Evolution. Degrees held soul 81 / vessel 90 / proof 31.
