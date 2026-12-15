# User-model identity integrity (v1.163.0)

Cycle accounting: constant user (P00); no Revenue/transaction claim.
Proof hole named: the sensitive-attribute refusal and owner-wins
contract of modules/user_model.py. Inventory units added: 0 (no
third-party application observed; records are not inventory).
Owner minutes: 0 requested, no queue addition. Degrees held:
soul 81, vessel 90, proof 31. Gate hardening is detached
accumulation (docs/87/88), not phase progress. Update, not
Evolution: no unknown-task improvement was independently measured.

## Measured before

- Sensitive refusal evaded by spelling, 5/5 accepted and stated:
  "mental-health", "health_status", "user_health",
  "political opinions", "religious-belief". The canonicalizer
  folded spaces but not hyphens, and the refusal matched the
  whole name only, so any prefix/suffix segment walked past it.
- Owner record demoted by respelling: observe(source="owner ")
  stored a non-owner source, and a later system observation
  overwrote the owner's value. Source identity was exact-string
  while attribute/user identity canonicalized.
- Invisible value (ZWSP+BOM) and NaN value stated at confidence
  0.9: blankness was strip()-blank, finiteness unchecked.
- threshold=0 (constructor or post-construction mutation) stated
  a confidence-0.01 record: the withhold-below-threshold rule
  switched off with no signal.
- The same DecisionTrace added twice gave pattern support 2;
  min_support 0/1/True accepted. ContextGraph with an unknown
  window returned [] (unmeasured read as no associations).

## Premise attack

- Premise: separator spelling is identity. Counterexample:
  mental-health vs mental_health above. Fate: fallen; _canon
  folds space/hyphen/slash to underscore for every identifier.
- Premise: sensitive means whole-name match. Counterexample:
  health_status. Fate: fallen; refusal is segment match
  (health_status, user_health, mental_health_score refused).
  Counter-premise: substring match. Counterexample:
  healthcare_spending would over-refuse. Fate: fallen; segment
  boundaries only, healthcare stays allowed.
- Premise: source is a free label. Counterexample: "owner "
  demotion. Fate: fallen for identity; source canonicalizes,
  unknown sources stay allowed labels (vocabulary undecided).
- Premise: support counts rows. Counterexample: duplicate trace.
  Fate: fallen; identical traces count once, WHY identity
  canonicalizes, min_support is an int >= 2.
- Premise: alias families / synonym attributes (wellness for
  health) are covered. Fate: undecided, not claimed; inventing a
  synonym vocabulary no caller agreed to would reopen alias
  evasion (same stance as docs/120).

## Change

_canonical separator folding; _is_sensitive segment match plus
plural forms; source canonicalized, note must be text; value
visible-blank/finite/non-empty-container validation with deep
copies in and out; threshold in (0,1] revalidated on every
state/effective call, now validated finite; patterns dedupe
identical traces and validate min_support; ContextGraph
validates model type, window and mutated min_support.
