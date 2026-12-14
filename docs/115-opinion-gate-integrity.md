# Opinion gate integrity (v1.118.0)

Cycle accounting: constant user (P00), via the proof gate on the
external-opinion gates (docs/50) that scope autonomy, freeze
proliferation, demote degrees and floor synthetic training.
Proof hole named: validity of modules/opinion_gate.py, whose
autonomy_scope is the rule that unproven competence never gets
autonomous scope. Inventory units added: 0. Owner minutes
requested: 0 (no queue addition). Degrees held: soul 81,
vessel 90, proof 31. Update, not Evolution; gate hardening is
not phase-one progress (docs/87/88). No consultation with
another AI this cycle.

## Measured before

Run directly against the module. autonomy_scope(NaN, reversible)
returned "autonomous": NaN fell through both competence
comparisons into the strongest scope, and autonomy_scope(NaN,
irreversible) returned "owner-confirm" instead of "owner".
inf, 1.5 and True competence also returned "autonomous";
reversible="no" (truthy string) returned "autonomous" at 0.9;
string competence raised TypeError. proliferation_allowed
(" Role ") and ("ROLE") returned allowed "not proliferation
kind", and whitespace proof_hole/measurement/external_evidence
counted as closing a named proof hole. degree_report with
value NaN or "high", empty name, or whitespace definitions
returned status "capability", label "calibrated".
training_allowed(50.5) met the floor, and minimum=0 or -1 let
zero human-validated examples train. cycle_worth_running(" ",
" ") ran. link_hit_rate(-5, 10) = -1.0 identifiable,
(10, -5) = 2.0 identifiable, (NaN, 1) = NaN identifiable.

Falsifier pre-registered: any unmeasured shape still expanding
autonomy scope, evading the freeze, claiming calibrated, or
reporting an identifiable rate outside [0,1] means rollback.

## Dialectic and premise attack

- Thesis: callers pass a measured competence in [0,1] and real
  booleans; comparisons are the gate. Antithesis: NaN is what a
  failed competence measurement produces, and it inverted the
  gate exactly as in adoption (docs/112) and credibility
  (docs/114), here granting the widest scope and weakening the
  irreversible owner stop. Synthesis: invalid competence or
  non-bool reversibility returns "owner", the safest scope;
  unmeasured is not proven (docs/91).
- Premise: kind identity is exact spelling, unknown kinds are
  free. Attack: " Role " evaded the freeze, the same respelling
  hole as docs/109-114. Fate: fallen for listed kinds, which
  canonicalize strip+casefold; unknown non-empty kinds stay
  allowed by design (the freeze lists kinds, it is not a
  whitelist), and blank/non-string kind is unmeasured, frozen.
  Alias kinds ("roles", "persona") still evade, undecided.
- Premise: truthy fields name a proof hole, a definition, a
  falsifiable claim. Attack: whitespace named nothing yet
  allowed proliferation, calibrated a degree and ran a cycle.
  Fate: fallen; fields must be non-empty strings. Whether the
  named hole is real remains caller-asserted, undecided.
- Premise: this makes autonomy scoping trustworthy. Fate:
  fallen. Competence proof itself is still a caller-supplied
  number with no provenance check, and no caller outside tests
  exists in-repo, so field effect is unmeasured; proof 31 held.

## Competition

Three candidate fixes: (1) clamp competence into [0,1],
(2) raise on invalid input, (3) return each gate's safest
existing verdict (owner / frozen / demoted / blocked / park /
unidentifiable). (1) fell: NaN clamps to maximum, measured in
docs/114. (2) fell: these gates return verdicts by design and
a raise in a scope check invites a caller-side default.
(3) won: same shapes, normal paths unchanged.

## Implemented

_finite_number/_nonempty_str/_count guards in opinion_gate.py:
competence finite non-bool in [0,1] and reversibility exactly
bool, else "owner"; kind canonicalizes, blank kind frozen,
hole/measurement/evidence non-empty strings; degree name
non-empty and value finite, else demoted with the invalid
field named in missing; training counts non-negative ints and
minimum a positive int; cycle claim/evidence non-empty
strings; link counts non-negative ints. All measured shapes
above now take the safe verdict; existing tests unchanged and
passing, +1 regression test. Backtest: opinion_gate has no
caller outside its tests in-repo, so no recorded verdict
changes; labeled thought data is the shape table above.
