# Chain owner-boundary integrity (v1.123.0)

Cycle accounting: constant user (P00), via the owner stops (spending,
external sending, irreversible, people/contract) that the chain
scheduler is supposed to enforce. Proof hole named: validity of
modules/chain.py owner-boundary classification. Inventory units
added: 0. Owner minutes requested: 0 (no queue addition). Degrees
held: soul 81, vessel 90, proof 31. Update, not Evolution; gate
hardening is detached accumulation, not phase-one progress
(docs/87/88). No consultation with another AI this cycle.

## Measured before

Run directly against the module. schedule() returned action "run"
(auto-run) for owner kinds respelled six ways: "external sending",
"external-sending", "external_sending" plus a zero-width space,
fullwidth "spending", and "people/contract" — kind identity was
strip+lower only. impact=True and cost_minutes=True were accepted
(bool as 1.0/1 minute), impact="0.5" raised a raw TypeError, blank
and whitespace step names ran, depends_on="decision" (bare string)
iterated characters into blocked_dependency, "Decision" and
"decision " coexisted as distinct steps, and a dependent naming
"Pay" for owner step "pay" was blocked_dependency rather than
blocked_owner (safe direction, wrong reason). Post-construction
mutation was never revalidated.

Falsifier pre-registered: any respelled owner kind still returning
"run", or any invalid shape above still accepted, means rollback.

## Dialectic and premise attack

- Thesis: kind is a controlled internal vocabulary, exact spelling
  is fine. Antithesis: measured above; records are hand-written and
  serialized across brains (docs/98 brain replaceability), and one
  separator change converted an owner stop into auto-run. Fate:
  fallen; kind identity is canonical (NFKC, format chars removed,
  casefold, separator runs folded to underscore).
- Premise: map synonyms too ("payment", "irreversible_action").
  Attack: invents a vocabulary no caller agreed to; every alias
  added invites the next unlisted alias, and false owner-blocking
  of analysis steps hides work. Fate: fallen for now; synonyms
  stay analysis-class, recorded undecided, same as docs/115/118
  alias handling.
- Premise: construction-time validation is enough. Attack: Step is
  a mutable dataclass; tests already mutate impact after
  construction, so kind/credibility mutation bypassed every check.
  Fate: fallen; schedule() revalidates each step.
- Premise: this closes the owner-stop proof hole. Attack: it only
  stops respelling of four known kinds in one scheduler; whether
  real work routes through this scheduler at all, and synonym
  kinds, stay unmeasured. Fate: fallen as a closure claim;
  proof 31 held.

## Competition

Three fixes: (1) raise on any kind not in a known set, (2) synonym
alias table, (3) canonical identity for known kinds, unknown kinds
unchanged. (1) fell: analysis sub-kinds are open-ended by design
(default "analysis", caller-defined kinds in examples). (2) fell
per premise attack. (3) won, matching docs/109-116 canonical
identity pattern.

## Implemented

canonical_kind/canonical_name in modules/chain.py; Step validates
non-blank string name, finite non-bool numerics, string kind,
tuple/list depends_on of non-blank names; schedule() revalidates
mutated steps, rejects canonical duplicate names, and resolves
dependencies canonically so owner dependents stay blocked_owner
under respelling. Backtest: in-repo callers are thinking_harness
deep_prompt (floats, default kind), starter chain_self_verification
and the module tests; valid shapes unchanged. Labeled thought data
this cycle is the measured shape table above.
