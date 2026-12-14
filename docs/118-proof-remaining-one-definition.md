# Proof-remaining one definition (v1.121.0)

Cycle accounting: constant user (P00), via the proof gate that decides
which metrics proxy evidence may move. Proof hole named: validity of
modules/proof_remaining.py, the remaining-proof gates cited for
human labels, calibration, link hit rate, queue completeness and
happiness. Inventory units added: 0. Owner minutes requested: 0
(no queue addition). Degrees held: soul 81, vessel 90, proof 31.
Update, not Evolution; gate hardening is not phase-one progress
(docs/87/88). No consultation with another AI this cycle.

## Measured before

Run directly against the module. It carried a second, looser copy of
claim_allowed than proxy_labels (hardened in docs/113):
claim_allowed("Human-Labels", "proxy", 1000) was allowed (no
canonicalization), claim_allowed("human_gold", "proxy", 1000) was
allowed (human_gold missing from its forbidden set), and
n=NaN/True/0.5/inf all counted as evidence. The same claim was
allowed or refused depending on which module the caller imported.
short_prediction_ok(True, True) and (3, "no") were True.
calibration_bins([(2,2)]) scored a perfect Brier 0.0 in no bin,
p=NaN poisoned the aggregate to NaN, p=-1 scored 1.0 in no bin,
(True,True) and y=0.5 scored as perfect calibration.
link_hit_rate(-5,10)=-1.0 and (10,-5)=2.0, the same defect fixed in
opinion_gate (docs/115) but not here. queue_completeness(10,20,0)
gave due_complete -1.0, negative missing gave 1.5.
happiness_proxy(-3)=-3, (True)=True, (NaN)=NaN: an unvalidated
happiness proxy claiming a value.

Falsifier pre-registered: any respelled forbidden metric allowed
with proxy evidence, any invalid count/probability producing a
number, or the two claim_allowed definitions diverging again means
rollback.

## Dialectic and premise attack

- Thesis: hardening proxy_labels closed the proxy-claim hole.
  Antithesis: a second definition of the same gate stayed loose, so
  the hole moved to whichever import a caller chose. Synthesis: one
  definition, re-exported; a test asserts identity, not just equal
  behavior today.
- Premise: invalid calibration pairs should be dropped so the rest
  still scores. Attack: dropping is selection; the dropped pairs are
  exactly the ones a broken predictor produces, so the surviving
  Brier is manufactured. Fate: fallen; invalid pairs raise.
- Premise: counts from internal callers are well-formed. Attack:
  NaN is what a failed measurement produces, and True is what a
  boolean flag produces; both compared as present evidence.
  Counterexample measured above. Fate: fallen; invalid counts are
  unmeasured (None), never a rate.
- Premise: alias metric names are covered. Attack: canonicalization
  covers respelling, not synonyms ("gold_labels"). Fate: undecided,
  same as docs/113.

## Competition

Three candidate fixes for the duplicate gate: (1) harden the copy in
place, (2) delete proof_remaining.claim_allowed, (3) re-export the
one definition. (1) fell: two definitions drift again, which is how
this hole opened. (2) fell: existing importers break for no proof
gain. (3) won: one definition, identity-tested.

## Implemented

proof_remaining re-exports proxy_labels.claim_allowed and
PROXY_FORBIDDEN_CLAIMS (PROXY_FORBIDDEN alias, same set object).
short_prediction_ok requires resolvable exactly True and a finite
non-bool horizon in [1,7]. calibration_bins raises ValueError on
p outside finite [0,1] or y not 0/1. link_hit_rate,
queue_completeness and happiness_proxy return None on invalid
counts (negative, bool, NaN, missing > total). Backtest: in-repo
callers are the module tests only; valid shapes unchanged
(queue 83/68/65 still 0.1807/0.2169, Brier example still 0.01).
Labeled thought data this cycle is the measured shape table above.
