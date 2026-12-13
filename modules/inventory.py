"""Integral inventory ledger (docs/92).

Owner problem (docs/87): derivative judgment (situation-indexed
capacity, stops when the owner stops) must become integral
inventory (keeps producing without the owner). Record count is
not inventory: gate-hardening commits accumulated for weeks while
observed third-party application stayed at zero.

Provisional unit (constructed, owner confirmation pending, so
counts here never raise proof): one judgment that a non-owner
applied correctly to a situation different from its origin,
verified by a family independent of both author and applier.

Hard rules:
- No named integration constant (user P00 > Revenue P0 >
  transaction P1) means detached accumulation, capped, never
  phase progress.
- Same-family application is a correlated observer (docs/91),
  discounted to record-only, not inventory.
- Author- or applier-judged correctness is circular: record-only.
- Owner time is a cost to reduce, not an input: unrecorded owner
  minutes are unmeasured (None), never zero.
- A cycle that names neither an inventory unit nor a proof hole
  is detached, however much it produced.
"""
from __future__ import annotations

CONSTANTS = ("user", "Revenue", "transaction")  # P00 > P0 > P1
PROOF = 0.31  # held; provisional unit cannot raise it


def classify_application(entry):
    """Classify one claimed application of a recorded judgment.

    entry keys: judgment_id, constant, author_family,
    applier_family, verifier_family, origin_situation,
    applied_situation, outcome (correct|incorrect|unknown).
    Returns {status: inventory|record_only|detached, reasons}.
    """
    reasons = []
    if entry.get("constant") not in CONSTANTS:
        return {"status": "detached",
                "reasons": ["no integration constant named"]}
    if not entry.get("applier_family") or \
            entry["applier_family"] == "owner":
        reasons.append("applier is owner or unnamed")
    if entry.get("applier_family") == entry.get("author_family"):
        reasons.append("same-family application (correlated)")
    verifier = entry.get("verifier_family")
    if not verifier or verifier in (entry.get("author_family"),
                                     entry.get("applier_family")):
        reasons.append("correctness not independently verified")
    if not entry.get("applied_situation") or \
            entry["applied_situation"] == entry.get("origin_situation"):
        reasons.append("not applied outside origin situation")
    if entry.get("outcome") != "correct":
        reasons.append("outcome not observed correct")
    if reasons:
        return {"status": "record_only", "reasons": reasons}
    return {"status": "inventory", "reasons": []}


def ledger_summary(entries):
    """Aggregate applications; unmeasured stays None, never 0."""
    counts = {"inventory": 0, "record_only": 0, "detached": 0}
    by_constant = {c: 0 for c in CONSTANTS}
    owner_minutes = []
    saved_minutes = []
    for e in entries:
        result = classify_application(e)
        counts[result["status"]] += 1
        if result["status"] == "inventory":
            by_constant[e["constant"]] += 1
        if e.get("owner_minutes") is not None:
            owner_minutes.append(e["owner_minutes"])
        if e.get("owner_minutes_saved_measured") is not None:
            saved_minutes.append(e["owner_minutes_saved_measured"])
    total = len(entries)
    return {
        "entries": total,
        **counts,
        "inventory_by_constant": by_constant,
        "detached_share": (counts["detached"] / total) if total else None,
        # None = unmeasured, not zero (docs/91).
        "owner_minutes_total": sum(owner_minutes) if owner_minutes else None,
        "owner_minutes_saved_measured":
            sum(saved_minutes) if saved_minutes else None,
        "unit_status": "constructed, owner confirmation pending",
        "proof": PROOF,
    }


def cycle_accounting(cycle):
    """Account one evolution cycle against docs/87/88.

    cycle keys: constant, inventory_units (int), proof_hole (str),
    proof_measurement, proof_falsifier, owner_minutes,
    queue_additions [{item, why_owner}].
    A cycle naming no constant, or neither inventory nor a proof
    hole, is detached; a hole without measurement and falsifier
    is naming, not closing (docs/96). Queue additions without why_owner are
    rejected: owner time is priced, the governor applies to the
    owner's labor too.
    """
    problems = []
    if cycle.get("constant") not in CONSTANTS:
        problems.append("no integration constant named")
    units = cycle.get("inventory_units")
    # bool is an int subclass; True is not one observed unit.
    if units is not None and (isinstance(units, bool)
                              or not isinstance(units, int) or units < 0):
        problems.append("inventory_units is not a non-negative count")
        units = 0
    hole = cycle.get("proof_hole")
    if hole is not None and not (isinstance(hole, str) and hole.strip()):
        problems.append("proof_hole is not a named hole")
        hole = None
    if hole and not (str(cycle.get("proof_measurement") or "").strip()
                     and str(cycle.get("proof_falsifier") or "").strip()):
        # docs/96: naming is necessary, not closing. A hole claim
        # without how it is measured and what result would falsify
        # or stop the cycle is a same-family proxy loophole: any
        # string ("x") accounted a cycle and exempted empty spin.
        problems.append("proof hole named without measurement/falsifier")
    if not units and not hole:
        problems.append("names neither inventory unit nor proof hole")
    rejected_queue = [q.get("item") for q in cycle.get("queue_additions", [])
                      if not q.get("why_owner")]
    if rejected_queue:
        problems.append("queue additions without why_owner: "
                        + ", ".join(str(i) for i in rejected_queue))
    return {
        "status": "detached" if problems else "accounted",
        "problems": problems,
        "constant": cycle.get("constant"),
        "inventory_units": units or 0,
        "proof_hole": hole,
        # Unrecorded owner time is unmeasured, never zero.
        "owner_minutes": cycle.get("owner_minutes"),
        "owner_time_measured": cycle.get("owner_minutes") is not None,
        "rejected_queue": rejected_queue,
    }


# --- History backtest (docs/94): detached share, measured as bounds ---
# Subject keywords are a proxy for intent, authored by the same family
# being measured, so this never counts inventory and never raises
# proof. Gate-hardening share is a lower bound on detached work
# (docs/87/88 name it detached); proof/problem shares are an upper
# bound on accounted work (a subject can mention proof while closing
# no hole). Unclassified stays unmeasured, never silently detached.
_GATE = ("skill-sync",)
_PROOF = ("backtest", "proof", "holdout", "gold", "blind", "measured")
_PROBLEM = ("problem", "contradiction", "observer", "inventory",
            "derivative", "purpose-function", "vision-definition")


def classify_commit_subject(subject):
    s = (subject or "").lower()
    if any(k in s for k in _GATE):
        return "gate_hardening_detached"
    if any(k in s for k in _PROBLEM):
        return "problem_statement"
    if any(k in s for k in _PROOF):
        return "proof_measurement"
    return "unclassified_unmeasured"


def history_backtest(subjects):
    counts = {"gate_hardening_detached": 0, "problem_statement": 0,
              "proof_measurement": 0, "unclassified_unmeasured": 0}
    for s in subjects:
        counts[classify_commit_subject(s)] += 1
    total = len(subjects)
    return {
        "commits": total,
        **counts,
        # Bounds, not point claims (same-family proxy, docs/94).
        "detached_share_lower_bound":
            counts["gate_hardening_detached"] / total if total else None,
        "accounted_share_upper_bound":
            (counts["problem_statement"] + counts["proof_measurement"])
            / total if total else None,
        "inventory_units": 0,  # subjects record no third-party use
        "proof": PROOF,
    }


# --- Pre-work cycle governor (docs/95) ---
# docs/94 decided gate hardening is not a default filler, but
# cycle_accounting only labels a cycle after the work is done.
# The governor moves the same rule before work: a proposal naming
# no constant, or neither an inventory unit nor a proof hole, is
# blocked, not recorded detached afterwards. Unclassified history
# stays unmeasured: it neither blocks nor allows by itself.
def cycle_governor(proposed, prior_statuses=()):
    """Decide allow/block before a cycle starts.

    proposed: same keys as cycle_accounting. prior_statuses:
    recent cycle statuses, newest last; two consecutive
    evidence-free (detached) cycles stop the next one too
    (empty-spin rule), unless it names a proof hole.
    Returns {decision: allow|block, reasons, accounting}.
    """
    accounting = cycle_accounting(proposed)
    reasons = list(accounting["problems"])
    recent = list(prior_statuses)[-2:]
    if len(recent) == 2 and all(s == "detached" for s in recent) \
            and not proposed.get("proof_hole"):
        reasons.append("two evidence-free cycles: stop, "
                       "next cycle must name a proof hole")
    return {"decision": "block" if reasons else "allow",
            "reasons": reasons, "accounting": accounting,
            "proof": PROOF}
