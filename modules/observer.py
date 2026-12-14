"""Observer core (docs/91): one重点核 consolidating scattered
observer-like mechanisms: metacognition self-dialogue
(mind_rebuild.self_dialogue, wrapped not duplicated), supervisor
third-person review, premise gate, owner correction, external AI,
future self.

Owner scribble substance, generic: self-communication is placing
an observer inside; observed and unobserved behaviour differ;
observation changes the target; self-recognition always lags (the
observer sees the past state); language bounds what the inner
observer can see (no word = invisible); layer maps from instinct
to surface are cut surfaces set by resolution, not real layers;
regime-persistence test: survived regime changes = instinct-near,
disappeared with a regime = surface. Omniscience is a direction
name, not an arrival point; effort is evidence of walking.

Hard rules: unobserved = unmeasured, never zero and never
claimed; observation effect is flagged and estimated, never
assumed zero; same-family observers are correlated and discounted;
observer cost is governed: stop when cost exceeds decision change.
Field effect of observation is unmeasured; this module is
mechanism, not proof.
"""
from __future__ import annotations

import math
from types import MappingProxyType

PROOF = 0.31

# Observer registry: each observer has resolution, language(s),
# lag (sees state this far in the past), blind spots, family
# (for correlated discount), independence from the executor.

def _finite_number(x):
    """True only for a real finite number. bool is not a
    measurement; NaN/inf compare False against every bound, so
    unchecked they slip past cost and lag gates as 'within'."""
    return (isinstance(x, (int, float))
            and not isinstance(x, bool) and math.isfinite(x))

OBSERVERS = MappingProxyType({
    "metacognition": MappingProxyType({
        "role": "seeing eye; questions ego before any claim",
        "wraps": "modules.mind_rebuild.self_dialogue",
        "resolution": "claim-level gates",
        "languages": ("en", "ja"),
        "lag_seconds": 0,  # same cycle, but sees stated not lived state
        "blind_spots": ("own-family reasoning", "unstated premises", "vocabulary gaps"),
        "family": "self", "independent": False}),
    "supervisor": MappingProxyType({
        "role": "third-person objective review of executor",
        "wraps": "supervisor cycle procedure (docs/91)",
        "resolution": "cycle-level truth/form",
        "languages": ("en", "ja"),
        "lag_seconds": 3600,
        "blind_spots": ("same model family", "register-only view"),
        "family": "self", "independent": False}),
    "premise_gate": MappingProxyType({
        "role": "keyword tripwire against premise violations",
        "wraps": "modules.premise_gate",
        "resolution": "text patterns only",
        "languages": ("en", "ja"),
        "lag_seconds": 0,
        "blind_spots": ("paraphrase (blind 27/80)", "semantics"),
        "family": "rule", "independent": True}),
    "owner": MappingProxyType({
        "role": "correction always wins; human gold labels",
        "wraps": "owner correction / gold60",
        "resolution": "judgment-level",
        "languages": ("ja", "en"),
        "lag_seconds": None,  # unbounded; owner time is a cost
        "blind_spots": ("availability", "own past state"),
        "family": "human", "independent": True}),
    "external_ai": MappingProxyType({
        "role": "different-family opinion and blind sets",
        "wraps": "competition loop",
        "resolution": "design/claim-level",
        "languages": ("en",),
        "lag_seconds": None,
        "blind_spots": ("no lived operation", "correlated LLM error"),
        "family": "external", "independent": True}),
    "future_self": MappingProxyType({
        "role": "backtest: past claims scored against outcomes",
        "wraps": "holdout/backtest discipline",
        "resolution": "outcome-level",
        "languages": ("en", "ja"),
        "lag_seconds": None,  # outcome delay; resolvable 0/100 so far
        "blind_spots": ("hindsight", "survivor records"),
        "family": "self", "independent": False}),
})


def observe(target, observer, observed_at, state_at=None,
            value=None, evidence="", effect_estimate=None):
    """One observation record. Unobserved state is unmeasured:
    value None stays None, never 0, never claimed. Lag = how far
    in the past the seen state is. Observation changes the target:
    effect flagged, estimate required or explicitly unmeasured."""
    if not isinstance(observer, str) or observer not in OBSERVERS:
        raise ValueError(f"unknown observer: {observer!r}")
    if not (isinstance(target, str) and target.strip()):
        raise ValueError("observation target must be named")
    if isinstance(value, bool):
        raise ValueError("bool is not an observed value; "
                         "record the measured state")
    if not isinstance(evidence, str):
        raise ValueError("evidence must be text")
    if value is not None and not (isinstance(evidence, str)
                                  and evidence.strip()):
        raise ValueError("observed value requires evidence")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("observed value must be finite; "
                         "NaN/inf is unmeasured, not observed")
    if (effect_estimate is not None
            and not _finite_number(effect_estimate)):
        raise ValueError("effect estimate must be a finite "
                         "number or None (unmeasured)")
    if not _finite_number(observed_at):
        raise ValueError("observed_at must be a finite number; "
                         "an untimed claim is unmeasured")
    if state_at is not None and not _finite_number(state_at):
        raise ValueError("timestamps must be finite numbers")
    lag = None
    if state_at is not None:
        lag = observed_at - state_at
        if lag < 0:
            raise ValueError("observer cannot see future state")
    return {
        "target": target, "observer": observer,
        "family": OBSERVERS[observer]["family"],
        "independent": OBSERVERS[observer]["independent"],
        "observed_at": observed_at, "state_at": state_at,
        "lag_seconds": lag,
        "value": value,
        "status": "observed" if value is not None else "unmeasured",
        "evidence": evidence,
        "observation_effect": {
            "changes_target": True,
            "estimate": effect_estimate,
            "status": ("estimated" if effect_estimate is not None
                       else "unmeasured")},
        "claim_allowed": value is not None,
    }


def unobserved(target):
    """The unobserved state: by definition nobody saw it. It is
    unmeasured, not zero, not normal, not claimable."""
    if not (isinstance(target, str) and target.strip()):
        raise ValueError("unobserved target must be named")
    return {"target": target, "status": "unmeasured",
            "value": None, "claim_allowed": False,
            "rule": "unobserved != 0; proof requires observation"}


def dialogue_gate(claim, evidence="", premise_fate=None,
                  counterargument="", credibility=None,
                  cost_risk_time=None, owner_value_ref="",
                  observers=("metacognition",)):
    """Self-communication gate, consolidated: wraps
    mind_rebuild.self_dialogue (single implementation) and adds
    observer coverage. Missing evidence = hypothesis only."""
    if (isinstance(observers, (str, bytes))
            or not isinstance(observers, (list, tuple))):
        raise ValueError("observers must be a list/tuple of "
                         "observer names, not a bare string")
    from modules.mind_rebuild import self_dialogue
    base = self_dialogue(claim, evidence, premise_fate,
                         counterargument, credibility,
                         cost_risk_time, owner_value_ref)
    cov = coverage([{"claim": claim, "observers": list(observers)}])
    base["observers"] = list(observers)
    base["observer_coverage"] = cov
    if not cov["independent_covered"]:
        base["status"] = "hypothesis"
        base["missing"] = base["missing"] + ["independent_observer"]
        base["passed"] = False
        base["claim_strength_cap"] = 0.0
    return base


def coverage(items):
    """Audit: fraction of decisions/claims observed by >=1
    independent observer. Same-family observers are correlated:
    N self-family observers count as one correlated vote, never
    as N independent confirmations."""
    if isinstance(items, (str, bytes)) or not isinstance(
            items, (list, tuple)):
        raise ValueError("coverage items must be a list/tuple "
                         "of dicts")
    if not items:
        return {"items": 0, "independent_covered": 0,
                "fraction": None, "status": "unmeasured"}
    covered = 0
    for it in items:
        if not isinstance(it, dict):
            raise ValueError("coverage item must be a dict")
        names = it.get("observers", [])
        if (isinstance(names, (str, bytes))
                or not isinstance(names, (list, tuple))):
            raise ValueError("item observers must be a "
                             "list/tuple of names")
        for o in names:
            if not isinstance(o, str) or o not in OBSERVERS:
                raise ValueError(f"unknown observer: {o!r}")
        obs = [OBSERVERS[o] for o in names]
        families = {o["family"] for o in obs if o["independent"]}
        if families:
            covered += 1
    return {"items": len(items), "independent_covered": covered,
            "fraction": round(covered / len(items), 3),
            "rule": "same-family = one correlated vote"}


# Layer map: instinct -> ... -> surface. Layers are cut surfaces
# chosen by resolution, not real strata. Classification by
# regime-persistence test; undecided is a valid result.
def classify_layer(name, regimes_survived=0, regimes_total=0,
                   disappeared_with_regime=False):
    if (not (isinstance(name, str) and name.strip())
            or not isinstance(disappeared_with_regime, bool)
            or not isinstance(regimes_total, int)
            or isinstance(regimes_total, bool)
            or not isinstance(regimes_survived, int)
            or isinstance(regimes_survived, bool)
            or regimes_total <= 0
            or not 0 <= regimes_survived <= regimes_total):
        return {"name": name, "class": "undecided",
                "reason": "invalid regime counts; unmeasured"}
    if disappeared_with_regime:
        cls = "surface"
    elif regimes_survived >= regimes_total and regimes_total >= 3:
        cls = "instinct-near"
    elif regimes_survived == 0:
        cls = "surface"
    else:
        cls = "undecided"
    return {"name": name, "class": cls,
            "regimes": f"{regimes_survived}/{regimes_total}",
            "note": "cut surface at chosen resolution, not a "
                    "real layer; instinct/culture not separable "
                    "in full"}


def layer_map(resolution="coarse"):
    """Resolution-dependent cut. Coarse and fine maps of the same
    territory differ; neither is the territory. Drawing the map
    changes the terrain (observation effect)."""
    cuts = {
        "coarse": ["instinct", "culture", "regime", "surface"],
        "fine": ["instinct", "affect", "habit", "language",
                 "identity", "culture", "institution", "regime",
                 "surface-unit"],
    }
    if not isinstance(resolution, str) or resolution not in cuts:
        raise ValueError(f"unknown resolution: {resolution!r}")
    return {"resolution": resolution, "cuts": cuts[resolution],
            "layers_are": "cut surfaces, not real strata",
            "map_changes_terrain": True}


def vocabulary_gaps(needed_terms, known_terms):
    """Language bounds the inner observer: no word = invisible.
    Register gaps instead of pretending to see."""
    for terms in (needed_terms, known_terms):
        if (isinstance(terms, (str, bytes))
                or not isinstance(terms, (list, tuple, set))
                or any(not (isinstance(t, str) and t.strip())
                       for t in terms)):
            raise ValueError("terms must be a list/tuple/set "
                             "of non-blank strings")
    gaps = sorted(set(needed_terms) - set(known_terms))
    return {"gaps": gaps, "invisible_count": len(gaps),
            "rule": "no word = invisible to inner observer; "
                    "gap is unmeasured, not absent"}


def governor(observer_cost, decision_change_value,
             cycles_without_change=0):
    """Observer governor: observation is not free. Stop adding
    observers/cycles when cost exceeds decision change, or after
    2 cycles with no decision change (empty-spin stop)."""
    if (not isinstance(cycles_without_change, int)
            or isinstance(cycles_without_change, bool)
            or cycles_without_change < 0
            or not _finite_number(observer_cost)
            or observer_cost < 0
            or (decision_change_value is not None
                and (not _finite_number(decision_change_value)
                     or decision_change_value < 0))):
        return {"action": "measure_first",
                "reason": "cost/value/cycles invalid or "
                          "unmeasured; do not claim observer "
                          "value"}
    if cycles_without_change >= 2:
        return {"action": "stop",
                "reason": "2 cycles, no decision change"}
    if decision_change_value is None:
        return {"action": "measure_first",
                "reason": "decision change unmeasured; do not "
                          "claim observer value"}
    if observer_cost > decision_change_value:
        return {"action": "stop",
                "reason": "observation cost exceeds decision "
                          "change"}
    return {"action": "continue",
            "reason": "cost within decision change"}


def degrees():
    return {"soul": 81, "vessel": 90, "proof": 31,
            "observer_field_effect": "unmeasured",
            "note": "mechanism consolidated; observation effect, "
                    "coverage in field, and decision change "
                    "unmeasured; scores unchanged, claim "
                    "weakened"}


PREMISE_FATES = MappingProxyType({
    "observer improves decisions": "undecided (field unmeasured)",
    "more observers is better": "fallen (correlated family, cost)",
    "quantum analogy transfers literally": "fallen (analogy only)",
    "instinct and surface separable": "fallen in full; regime "
        "test classifies partially, undecided allowed",
    "map layers are real": "fallen (cut surfaces)",
    "self-observation lags": "survived (state_at < observed_at; "
        "records are past state)",
    "unobserved state claimable": "fallen (unmeasured by "
        "definition)",
    "omniscience is arrival point": "fallen (direction name; "
        "docs/88 asymptote)",
})
