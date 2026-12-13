# Adoption gate integrity (v1.115.0)

Cycle accounting: constant user (P00). Proof hole named: validity of
the Evolution adoption claim itself (modules/evolution_kernel.adopt),
a different parent from holdout confirmation (docs/111), observer
(docs/110), inventory (docs/109) and judge agreement (docs/108).
adopt() is the gate that turns a measurement into "independent
unknown-task improvement" or "deletion is evolution"; if invalid
shapes adopt, every future unknown-task A/B result (set frozen,
docs/98) can be claimed without being measured. Inventory units
added: 0. Owner minutes requested: 0 (no queue addition). Degrees
held: soul 81, vessel 90, proof 31. Update, not Evolution. No
consultation with another AI this cycle.

## Measured before

Run directly against adopt(): 10 degenerate shapes all returned
decision "adopt". NaN after and NaN before (NaN compares False
against both < and ==, so a failed measurement fell through to the
improvement branch), after=inf, bool scores False->True, string
scores "1"->"2", evaluator "Claude " vs author "claude" (case and
whitespace made the same family "independent"), empty and None
author_family (unnamed author counted as independent), and
unknown_tasks="no" (truthy string) all adopted as "independent
unknown-task improvement". Equal scores with cost_delta=-inf
adopted as "equal, simpler/cheaper: deletion is evolution".
Normal improve / equal-simpler / regression paths were correct.

Falsifier pre-registered: any shape above still adopting means
rollback.

## Dialectic and premise attack

- Thesis: callers pass real scores from a frozen holdout; type
  checks are ceremony. Antithesis: NaN is exactly what a failed
  upstream measurement produces, and this gate converted it into
  the strongest claim the system makes. A gate whose failure mode
  is "adopt" inverts unmeasured into claimed. Synthesis: finite
  non-bool numbers for scores and deltas, canonical family
  identity, unknown_tasks exactly True; invalid is reject.
- Premise: reject vs rollback for invalid shapes. Attack: a NaN
  after-score might hide a regression, so rollback is safer.
  Fate: fallen. Rollback claims a measured regression; nothing was
  measured. Reject records unmeasured without claiming either
  direction, and the change simply does not ship.
- Premise: family identity is exact string equality. Attack: same
  human-label respelling hole as docs/109/111. Fate: fallen;
  strip+casefold, both families required non-empty. Alias families
  ("claude-2" judging "claude") still evade; a family registry
  stays undecided, as in docs/109.
- Premise: unknown_tasks truthiness is enough. Attack: "no", 1 and
  ["yes"] are truthy; the flag asserts the tasks were unknown, the
  load-bearing premise of the whole claim. Fate: fallen; exactly
  True required. Counterexample checked: no in-repo caller passes
  a non-bool (only tests call adopt).
- Premise: this closes the Evolution proof hole. Fate: fallen. No
  unknown-task score was run; advantage stays undecided (docs/98).
  This only stops shape-based adoption of that future measurement.
  benchmark_compare and pick_judge have the same shape class
  (NaN delta reports improved=False, so it underclaims; pick_judge
  compares families exactly) and stay undecided next candidates,
  not silently claimed covered.

## Competition

Three candidate fixes: (1) validate in callers, (2) structured
measurement object required by adopt, (3) guards inside adopt.
(1) fell: no production caller exists yet, so caller-side rules
would be unenforced convention. (2) fell for now: it changes the
API before the first real A/B caller exists to shape it; revisit
when that caller lands. (3) won: smallest change that makes the
claim unreachable by shape, normal paths unchanged.

## Implemented

adopt() refuses (decision reject) unless: evaluator and author
families are non-empty strings differing after strip+casefold;
unknown_tasks is True; before, after, complexity_delta and
cost_delta are finite non-bool numbers. All 10 measured shapes now
reject; normal adopt / equal-simpler adopt / regression rollback
unchanged. Backtest: adopt has no caller outside its tests, so no
recorded decision changes; the labeled thought data is the shape
table above (10 adopt -> 10 reject, 3 normal paths unchanged).
