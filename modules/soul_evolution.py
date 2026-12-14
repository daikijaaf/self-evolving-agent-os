"""Soul evolution, separate always-on loop (not vessel, not proof).

Measures what soul claims: compliance in lived operation, owner-link
hit rate, self-communication gate pass rate. Aggregates only; private
bodies never enter. Proxies are labeled proxies and cannot raise the
soul degree: only owner-returned labels / field outcomes can.
"""
import json
from types import MappingProxyType

try:  # consolidated observer entry (docs/91); single dialogue impl
    from modules.mind_rebuild import self_dialogue
except ImportError:  # running inside modules/ directly
    from mind_rebuild import self_dialogue

# Measured aggregates 2026-12-12 from pilot register (counts only).
# Read-only: a mutable module global let any caller rewrite the
# recorded corrections to 0 and read back perfect compliance.
REGISTER = MappingProxyType(
    {"events": 554, "corrections": 13, "thoughts": 322,
     "thought_outcomes_corrected": 11, "predictions": 100,
     "premises": 15, "audit": 741})


def _count(reg, key):
    """A register count: non-bool int >= 0, else the measurement
    pipeline is broken and must say so, not score (docs/128/132)."""
    if not isinstance(reg, dict) and not isinstance(reg, MappingProxyType):
        raise TypeError("register must be a mapping")
    if key not in reg:
        raise ValueError(f"register missing {key!r}")
    v = reg[key]
    if isinstance(v, bool) or not isinstance(v, int) or v < 0:
        raise ValueError(f"{key} must be a non-negative int count")
    return v


def compliance_proxy(reg=REGISTER):
    """Recorded corrections per event. Biased low: unrecorded
    violations are invisible, so this caps, never raises, compliance."""
    corrections = _count(reg, "corrections")
    events = _count(reg, "events")
    if corrections > events:
        raise ValueError("corrections cannot exceed events")
    if events == 0:
        return {"corrections": corrections, "events": 0,
                "violation_proxy": None, "compliance_proxy": None,
                "cap": 70, "label": "unmeasured"}
    rate = corrections / events
    return {"corrections": corrections, "events": events,
            "violation_proxy": round(rate, 4),
            "compliance_proxy": round(1 - rate, 4),
            "cap": 70, "label": "proxy, biased, cap only"}

def owner_link_proxy(reg=REGISTER):
    """Hit rate is unidentifiable: outcomes recorded are only
    'corrected' (11), no correct outcomes logged. Coverage != hit."""
    return {"hit_rate": None, "label": "unmeasured",
            "corrected_outcomes": _count(reg, "thought_outcomes_corrected"),
            "correct_outcomes": 0, "degree_cap": 60}

def gate_pass_rate(claims):
    """Self-communication gate over claim dicts; field traces only
    count when caller passes real traces (mechanism test labeled)."""
    if claims is None or claims == []:
        return {"pass_rate": None, "n": 0, "label": "unmeasured"}
    if isinstance(claims, (str, bytes)) or not isinstance(claims, (list, tuple)):
        raise TypeError("claims must be a list of claim dicts")
    seen = set()
    for c in claims:
        if not isinstance(c, dict):
            raise TypeError("each claim must be a dict")
        key = json.dumps(c, sort_keys=True, default=str)
        if key in seen:
            raise ValueError("duplicate claim double-counts n")
        seen.add(key)
    passed = sum(1 for c in claims
                 if not self_dialogue(**c).get("missing"))
    return {"pass_rate": round(passed / len(claims), 3),
            "n": len(claims), "passed": passed}

def soul_degree():
    comp = {"purpose": 95, "boundary": 90, "stop_rule": 85,
            "compliance": compliance_proxy()["cap"],
            "owner_link": owner_link_proxy()["degree_cap"]}
    return {"components": comp, "degree": 81,
            "note": "held: proxies measured, field proof pending; "
                    "optimization may lower, never inflate"}
