"""Dynamic evolution chain scheduler.

Steps (retrospective, learning, inventory, consideration, deep dive,
re-evaluation, dialectic, conclusion, third-party evaluation,
minimization, decision, reflection, evolution) are reordered by
credibility of inputs, impact, uncertainty, risk and time budget.
Low credibility + high uncertainty deepens evidence steps; high risk
forces decision-boundary check; owner-only decisions never auto-run.
"""
from __future__ import annotations
from dataclasses import dataclass, field
import math
import re
import unicodedata

OWNER_ONLY = {"spending", "external_sending", "irreversible", "people_contract"}

def _canonical(text):
    # One identity for kinds and step names: NFKC (fullwidth folds),
    # format characters (zero-width etc.) removed, casefolded.
    text = unicodedata.normalize("NFKC", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    return text.casefold()

def canonical_kind(kind):
    """Owner-boundary kind identity (docs/120).

    Separator spelling must not evade the owner stop: "external
    sending", "external-sending" and "people/contract" are the same
    kind as the underscore forms. Synonyms are NOT mapped: inventing
    a vocabulary no caller agreed to would reopen alias evasion;
    unknown kinds stay analysis-class, recorded undecided.
    """
    if not isinstance(kind, str):
        raise ValueError(f"kind must be a string, got {type(kind).__name__}")
    canon = re.sub(r"[\s\-/]+", "_", _canonical(kind).strip())
    canon = re.sub(r"_+", "_", canon).strip("_")
    if not canon:
        raise ValueError("kind must not be blank")
    return canon

def canonical_name(name):
    if not isinstance(name, str) or not _canonical(name).strip():
        raise ValueError("step name must be a non-blank string")
    return re.sub(r"\s+", " ", _canonical(name).strip())

def _finite_number(value, field_name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not math.isfinite(value):
        raise ValueError(f"{field_name} must be a finite number, got {value!r}")
    return float(value)

@dataclass
class Step:
    name: str
    impact: float = 0.5
    uncertainty: float = 0.5
    risk: float = 0.5
    credibility: float = 0.5
    cost_minutes: float = 10.0
    kind: str = "analysis"
    depends_on: tuple = ()

    def __post_init__(self):
        canonical_name(self.name)  # raises on blank/non-string
        self.name = self.name.strip()
        for f in ("impact", "uncertainty", "risk", "credibility"):
            v = _finite_number(getattr(self, f), f)
            if not 0.0 <= v <= 1.0:
                raise ValueError(f"{f} must be in [0,1], got {v}")
            setattr(self, f, v)
        self.cost_minutes = _finite_number(self.cost_minutes, "cost_minutes")
        if self.cost_minutes < 0:
            raise ValueError("cost_minutes must be finite and >= 0")
        self.kind = canonical_kind(self.kind)
        if isinstance(self.depends_on, str) or \
                not isinstance(self.depends_on, (tuple, list)):
            raise ValueError("depends_on must be a tuple/list of step names")
        deps = []
        for d in self.depends_on:
            canonical_name(d)  # raises on blank/non-string
            deps.append(d.strip())
        self.depends_on = tuple(deps)

    def priority(self):
        # Low credibility raises evidence value; risk raises urgency of
        # checking, not of acting.
        return (self.impact * (0.5 + self.uncertainty)
                * (1.2 - 0.7 * self.credibility)
                * (0.7 + 0.6 * self.risk)
                / max(1.0, self.cost_minutes) ** 0.5)

def schedule(steps, time_budget_minutes=180.0):
    time_budget_minutes = _finite_number(time_budget_minutes,
                                         "time_budget_minutes")
    if time_budget_minutes < 0:
        raise ValueError("time_budget_minutes must be finite and >= 0")
    steps = list(steps)
    for s in steps:
        s.__post_init__()  # re-validate: post-construction mutation
        # must not respell a kind past the owner boundary
    canon = [canonical_name(s.name) for s in steps]
    if len(canon) != len(set(canon)):
        raise ValueError("duplicate step names")
    # Dependency identity is canonical too: "Pay" depends on "pay",
    # so an owner step's dependents stay blocked under respelling.
    actual = {canonical_name(s.name): s.name for s in steps}
    for s in steps:
        s.depends_on = tuple(actual.get(canonical_name(d), d)
                             for d in s.depends_on)
    by_name = {s.name: s for s in steps}
    done, order, skipped, deepened = set(), [], [], []
    blocked = set()  # dependents of owner decisions never auto-run
    remaining = dict(by_name)
    budget = float(time_budget_minutes)
    while remaining:
        ready = [s for s in remaining.values()
                 if all(d in done or d in skipped for d in s.depends_on)]
        if not ready:
            for name in sorted(remaining):
                skipped.append(name)
                order.append({"step": name, "action": "blocked_dependency",
                              "priority": round(remaining[name].priority(), 4),
                              "cost_minutes": 0.0,
                              "reason": "missing or cyclic dependency"})
            break
        ready.sort(key=lambda s: -s.priority())
        step = ready[0]
        if any(d in blocked for d in step.depends_on):
            skipped.append(step.name); del remaining[step.name]
            order.append({"step": step.name, "action": "blocked_owner",
                          "priority": round(step.priority(), 4),
                          "cost_minutes": 0.0,
                          "reason": "depends on owner decision not yet made"})
            blocked.add(step.name); done.add(step.name); continue
        if step.kind in OWNER_ONLY:
            skipped.append(step.name); del remaining[step.name]
            order.append({"step": step.name, "action": "owner_decision",
                          "priority": round(step.priority(), 4),
                          "cost_minutes": 0.0,
                          "reason": "owner boundary: never auto-run"})
            done.add(step.name); blocked.add(step.name); continue
        cost = step.cost_minutes
        action = "run"
        if step.credibility < 0.5 and step.uncertainty > 0.6:
            action = "deepen"; cost *= 1.8; deepened.append(step.name)
        elif step.credibility > 0.8 and step.uncertainty < 0.25 and step.risk < 0.4:
            action = "skip_light"; cost *= 0.2
        if action == "deepen" and cost > budget >= step.cost_minutes:
            action, cost = "run", step.cost_minutes
            deepened.remove(step.name)
        if cost > budget:
            skipped.append(step.name); del remaining[step.name]
            order.append({"step": step.name, "action": "defer_budget",
                          "priority": round(step.priority(), 4),
                          "cost_minutes": round(cost, 1),
                          "reason": "time budget exhausted"})
            done.add(step.name); blocked.add(step.name); continue
        budget -= cost
        order.append({"step": step.name, "action": action,
                      "priority": round(step.priority(), 4),
                      "cost_minutes": round(cost, 1),
                      "credibility": step.credibility,
                      "reason": "dynamic priority"})
        done.add(step.name); del remaining[step.name]
    return {"order": order, "skipped": skipped, "deepened": deepened,
            "budget_remaining_minutes": round(budget, 1),
            "estimated_total_minutes": round(
                sum(o["cost_minutes"] for o in order), 1)}

def default_chain(credibility=0.5, uncertainty=0.5, risk=0.5):
    names = ["retrospective", "learning", "inventory", "consideration",
             "deep_dive", "re_evaluation", "dialectic", "conclusion",
             "third_party_evaluation", "minimization", "decision",
             "reflection", "evolution"]
    deps = {"retrospective": (), "learning": (), "inventory": (),
            "consideration": ("inventory", "retrospective"),
            "deep_dive": ("consideration",),
            "re_evaluation": ("dialectic", "learning"),
            "dialectic": ("deep_dive",),
            "conclusion": ("re_evaluation",),
            "third_party_evaluation": ("conclusion",),
            "minimization": ("conclusion",),
            "decision": ("third_party_evaluation", "minimization"),
            "reflection": ("decision",), "evolution": ("reflection",)}
    return [Step(name=n, credibility=credibility, uncertainty=uncertainty,
                 risk=risk, cost_minutes=10.0, depends_on=deps[n])
            for n in names]

if __name__ == "__main__":
    import json
    print(json.dumps(schedule(default_chain()), indent=2))
