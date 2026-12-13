# Integral inventory ledger (v1.95)

Constant served: user (P00). Proof hole named: accumulation was
unmeasured (docs/87/88); records accumulated while nobody could
say how much inventory exists. This cycle builds the measuring
instrument, not inventory itself. Owner minutes this cycle: 0
(no queue addition; the unit confirmation stays queued from
docs/87 with why_owner already recorded there).

## Premise attack

- "Record count is inventory." Fallen. Counterexample from this
  repository: 126 commits, weeks of gate hardening, and zero
  recorded applications of a judgment by a third party outside
  its origin situation. Volume rose; inventory did not move.
- "The agent applying its own judgment in a new chat is
  inventory." Fallen. Same-family application is a correlated
  observer (docs/91): one vote, not independent evidence.
- "Correctness can be judged by the author or applier." Fallen.
  Circular; the proxy-label lesson (v1.58) already showed
  self-judged agreement inflates.
- "The unit (third party applies correctly without the owner,
  application observed) is the right unit." Undecided. It is a
  constructed definition, owner confirmation pending; counts
  under it are provisional and cannot raise proof.
- "Inventory that costs more owner time than it saves is still
  progress." Fallen under docs/88: owner time is a cost to
  reduce. The ledger therefore carries owner_minutes and
  measured saved minutes; unrecorded is None (unmeasured),
  never zero.

## Competition idea, rejected

Unit = revenue per recorded judgment. Rejected: earning is a
later phase, demoted now (docs/88); pricing inventory in revenue
would promote a means above the user constant.

## Mechanism (modules/inventory.py)

- classify_application: inventory only when a constant is named
  (user/Revenue/transaction), applier is non-owner and a
  different family from the author, verifier is independent of
  both, applied situation differs from origin, outcome observed
  correct. No constant = detached; anything else failing =
  record_only with reasons.
- ledger_summary: counts by status and constant, detached
  share, owner time totals with None for unmeasured.
- cycle_accounting: a cycle naming no constant, or neither an
  inventory unit nor a proof hole, is detached; queue additions
  without why_owner are rejected.

## Backtest (all-logs definition, anonymized aggregate)

Applied to this repository's own history as the record set:
126 commits are records; recorded third-party applications
found: 0. Inventory under the provisional unit: 0 measured.
That is a measurement of absence in the records searched, not
proof that no application ever happened off-record; off-record
application is unmeasured. Detached accumulation (gate
hardening, docs/90) is now classifiable as such instead of
counting as phase progress.

## Labeled thought data

- premise: record count = inventory / fate: fallen /
  evidence: 126 commits, 0 third-party applications recorded.
- premise: same-family reuse = inventory / fate: fallen /
  evidence: correlated-observer discount, docs/91.
- premise: provisional unit is correct / fate: undecided /
  evidence: constructed, owner confirmation pending.
- decision: build ledger before producing more records /
  uncertainty: unit may be redefined by owner, ledger fields
  would need remapping, classification logic survives.

Degrees held: soul 81 / vessel 90 / proof 31. Update, not
Evolution: no unknown-task improvement independently measured.
Next hole: first real application record (needs a third-party
applier and independent verifier), or owner confirmation of
the unit; until then inventory stays 0 measured.
