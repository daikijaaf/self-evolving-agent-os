# Parent sub-hole cap (v1.110.0)

Cycle accounting: constant user (P00). Proof hole named: the cycle
governor (docs/95-97) blocks repeating one unclosed hole by exact
string, but sub-hole decomposition evades it. Inventory units
added: 0. Owner minutes requested: 0 (no queue addition; the
parent hole needs owner labeling and that decision stays with the
owner, not re-asked here). Degrees held: soul 81, vessel 90,
proof 31. Update, not Evolution. No consultation with another AI
this cycle. Skill-sync accounted rate before this commit: 73.8%
(31/42, waived 0); blocked are pre-gate commits leaving the
window, not waivers.

## Measured before (backtest over all history subjects)

- 141 commits: gate-hardening detached 16, problem statement 10,
  proof measurement 34, unclassified unmeasured 81. Detached
  share lower bound 11.3%, accounted share upper bound 31.2%,
  inventory 0. Last 30: detached lower bound 36.7% (11/30).
- The last seven cycles (docs/100-106) were extractor sub-holes:
  harness, attribution, gold-set, per-class, blank line,
  canonical duplicate, invisible-format duplicate. Each closed
  its own sub-hole; the parent hole, real recall on new frozen
  human gold, stayed unmeasured in every one, and inventory
  stayed 0. Replaying that shape through cycle_governor before
  this change: 7/7 allow, because no sub-hole string repeats.

## Dialectic and premise attack

- Thesis: sub-holes are real integrity work; each refused a
  measured inflation shape. Antithesis: a parent that never gets
  measured turns integrity into detached accumulation (docs/87/
  88, 94), however real each step is. Synthesis: cap sub-holes
  per parent; the next cycle must measure the parent or move.
- Premise: cap of 3 is the right threshold. Counterexample: a
  parent needing four genuinely independent integrity fixes
  before it can be measured at all. Fate: undecided as a value;
  3 is constructed and labeled, chosen below the measured run
  of 7 and above one decomposition step. It blocks only cycles
  that neither close the parent nor change hole.
- Premise: parent identity can be self-declared. Attack:
  omitting or renaming parent_hole evades the cap exactly as
  renaming proof_hole evaded docs/97. Fate: fallen as a
  guarantee; survives as a visible commitment. Omission stays
  undecided, not silently claimed covered; a semantic-similarity
  rule was rejected this cycle because extractor recall vs
  precision share tokens yet are distinct holes.
- Premise: this closes the extractor proof hole. Fate: fallen.
  Real recall is still unmeasured pending new frozen human gold.

## Implemented

- modules/inventory.py: PARENT_SUBHOLE_CAP = 3. cycle_governor
  blocks a proposal whose parent_hole already has 3 prior audits
  with no parent closure recorded, unless closes_parent=True.
  closure_audit carries parent_hole and parent_closed from the
  outcome, so parent closure is recorded, not assumed.
- Tests: 2 new (7-cycle replay allows 3, blocks 4;
  parent-closing and different-parent proposals allow; recorded
  parent closure reopens sub-holes), all module tests pass.

## Measured after

- Replay of the docs/100-106 shape: allow, allow, allow, then
  block x4. Parent-closing proposal: allow. Different parent:
  allow. Labeled thought data: labels are same-family proxy
  (commit subjects, replayed shapes), human_gold=false; usable
  for stopping detached cycles, never for raising proof.
- Competition idea recorded, not run: token-overlap parent
  matching vs declared parent, scored on the 141-subject history
  for false blocks on distinct holes sharing vocabulary; run
  only if omission evasion is measured, not by structure alone.

## Decision

Ship the cap; stop the extractor sub-hole run here. Next step on
the parent hole is unchanged and owner-gated: new frozen human
gold. Until then cycles must name a different hole or an
inventory unit, or be recorded detached.
