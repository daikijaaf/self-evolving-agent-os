"""Brain-replaceable declarative extractor prototype. Stdlib only.

Root cause it addresses (docs/98): the marker-type extractor scored
recall 0/48 because all gold items were declarative sentences with no
utterance markers. Premise attacked: "an LLM extractor fixes this" --
without a frozen gold set and a scoring contract it only moves the
definition, and a capability bound to one hosted model violates the
core-migration direction (OS code is the core, brains are replaceable).

Design: a deterministic declarative fallback (no model at all) plus a
brain adapter. Any callable text -> label (or {"kind": label}) may act
as a brain; its output is validated against KINDS, and invalid output
or an exception falls back to the declarative extractor, with the
source recorded. No capability depends on one brain's behaviour.

Scoring refuses a gold set whose SHA-256 differs from the frozen hash
recorded before scoring, so a scored set cannot be silently retuned.
Synthetic scores here are a harness check, not proof on real data:
the real proof hole stays open until scored once on new frozen
human gold. Unmeasured stays unmeasured, never zero-claimed.
"""
from __future__ import annotations
import hashlib, json, re, unicodedata

KINDS = ("action", "decision", "question", "risk", "commitment",
         "watchlist", "none")

# Declarative cues (EN/JA): statements of fact about work state, not
# utterance markers ("please", "TODO:"). Order matters: commitment and
# decision before generic action, question before risk.
_CUES = (
    ("question", r"(\?|？|未定|要確認|どうするか|whether to|unclear (if|whether)|open question)"),
    ("commitment", r"(約束|引き受け|担当する|までに(提出|完了|送付)|i will deliver|committed to|promised|deadline is)"),
    ("decision", r"(決定した|決まった|採用する|見送る|decided|decision is|approved|rejected the)"),
    ("risk", r"(リスク|遅延の恐れ|懸念|risk of|might miss|at risk|blocker)"),
    ("watchlist", r"(様子見|監視|ウォッチ|watch(ing)? (for|list)|monitor(ing)?\b|keep an eye)"),
    ("action", r"(実施する|対応中|作業中|進めている|is (being|now) (done|handled)|in progress|working on|scheduled for)"),
)
_COMPILED = tuple((k, re.compile(p, re.IGNORECASE)) for k, p in _CUES)


def _visible(text):
    """Text with format characters (Unicode Cf) removed.

    docs/160: a line of only ZWSP/BOM/word-joiner (or any other Cf,
    incl. ZWNJ/ZWJ/soft hyphen with no base character to join or
    break) renders nothing; it is blank, not an observation. This
    decides blankness only: lines with visible content keep their
    Cf characters, so the docs/106 undecided merge question for
    ZWNJ/ZWJ/soft hyphen inside real text is untouched.
    """
    return "".join(c for c in text
                   if unicodedata.category(c) != "Cf")


def extract_declarative(text):
    """Deterministic fallback. Returns (kind, source). Abstains as
    'none' when no declarative cue matches; never guesses.

    docs/160: non-text input raises (measured before: None read as
    a measured 'none', 123/True/list crashed with AttributeError);
    unmeasured input must not read as a label. Blank or
    invisible-only text keeps the established declarative_empty.
    """
    if not isinstance(text, str):
        raise ValueError("text must be a string; non-text input is "
                         "unmeasured, not 'none'")
    # Blankness is judged on visible text; cue matching still sees
    # the original, so a Cf-split cue abstains (recorded limit, a
    # brain must cover it) rather than silently changing scores on
    # an already-frozen gold set.
    t = text.strip()
    if not _visible(text).strip():
        return "none", "declarative_empty"
    for kind, pat in _COMPILED:
        if pat.search(t):
            return kind, "declarative"
    return "none", "declarative_abstain"


def extract(text, brain=None, brain_id=None):
    """Extract with an optional replaceable brain.

    brain: callable(text) -> label str or {"kind": label}. Invalid
    label, wrong type, or exception -> declarative fallback, recorded
    in source as brain_fallback:<reason>. brain_id is recorded so a
    score can never be attributed to an unnamed model.
    """
    if not isinstance(text, str):
        raise ValueError("text must be a string; non-text input is "
                         "unmeasured, not a label a brain can claim")
    # docs/160: a brain_id of only format characters passed the
    # strip() check and named nothing visible; attribution needs a
    # visible name.
    if brain is not None and not (isinstance(brain_id, str)
                                  and _visible(brain_id).strip()):
        raise ValueError("brain requires a non-empty brain_id; "
                         "an unnamed brain score is unattributable")
    if brain is None and brain_id is not None:
        raise ValueError("brain_id without a brain; a declarative "
                         "score must not carry a brain's name")
    if brain is None:
        kind, source = extract_declarative(text)
        return {"kind": kind, "source": source, "brain_id": None}
    try:
        out = brain(text)
    except Exception as exc:  # brain failure must not break the core
        kind, _ = extract_declarative(text)
        return {"kind": kind, "source": "brain_fallback:exception",
                "brain_id": brain_id, "error": type(exc).__name__}
    label = out.get("kind") if isinstance(out, dict) else out
    if label not in KINDS:
        kind, _ = extract_declarative(text)
        return {"kind": kind, "source": "brain_fallback:invalid_label",
                "brain_id": brain_id}
    return {"kind": label, "source": "brain", "brain_id": brain_id}


def gold_hash(rows):
    canon = json.dumps(rows, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def score_frozen(rows, frozen_hash, brain=None, brain_id=None):
    """Score once against a frozen gold set.

    rows: [{"id","line","gold"}]. Refuses (ValueError) if the set no
    longer matches frozen_hash: retuning after seeing gold must use a
    new set and a new hash, never edit the scored one.
    """
    if not isinstance(rows, list) or not rows:
        raise ValueError("gold set must be a non-empty list; "
                         "an empty set scores nothing")
    seen = set()
    seen_lines = set()
    class_counts = {k: 0 for k in KINDS}
    for r in rows:
        if not isinstance(r, dict) or not isinstance(r.get("id"), str) \
                or not _visible(r["id"]).strip() \
                or not isinstance(r.get("line"), str):
            raise ValueError("each gold row needs a non-empty string id "
                             "and a string line")
        if r["id"] in seen:
            raise ValueError("duplicate gold id %r; duplicates inflate n"
                             % r["id"])
        seen.add(r["id"])
        # docs/104: a blank line is no observation. The fallback
        # abstains on empty input by construction, so gold "none" on
        # a blank row is a guaranteed-correct free point that
        # inflates n and exact_match; gold non-none on blank is a
        # guaranteed miss. Either way it measures nothing.
        # docs/160: docs/104 (blank) and docs/106 (invisible-format
        # duplicates) intersected here: a line of only ZWSP/BOM/
        # word-joiner passed strip(), abstained by construction,
        # and scored a guaranteed gold-none point (measured n=2,
        # exact 2/2, precision/recall 1.0). Blankness is visible
        # blankness, for every Cf with no base character.
        if not _visible(r["line"]).strip():
            raise ValueError("gold row %r has a blank line; a blank "
                             "row is not an observation and must not "
                             "inflate n" % r["id"])
        # docs/102: the same line under distinct ids is still one
        # observation. Whitespace variants are the same line; case and
        # punctuation are not normalized (undecided, may carry meaning).
        # docs/105: canonically equivalent lines (NFC vs NFD) are the
        # same text in different bytes; measured, one risk line in
        # both forms scored n=2 exact 2/2. NFC only: compatibility
        # forms (NFKC) can carry meaning and stay undecided.
        # docs/106: measured, appending/inserting ZWSP, word joiner or
        # BOM to the same risk line scored n=2 exact 2/2 in 9/9
        # shapes (cue intact); those three render nothing and carry
        # no label meaning, so they are stripped for this comparison
        # only. ZWNJ/ZWJ (script/emoji semantics) and soft hyphen
        # (visible at a break) also inflated in measurement but stay
        # undecided, not silently merged.
        stripped = "".join(c for c in r["line"]
                           if c not in "\u200b\u2060\ufeff")
        norm = " ".join(unicodedata.normalize("NFC", stripped).split())
        if norm in seen_lines:
            raise ValueError("duplicate gold line %r under distinct ids; "
                             "one observation must not inflate n or carry "
                             "conflicting gold" % norm)
        seen_lines.add(norm)
        if r.get("gold") not in KINDS:
            raise ValueError("gold label %r not in KINDS; invalid gold "
                             "must not be silently scored" % (r.get("gold"),))
        class_counts[r["gold"]] += 1
    if class_counts["none"] == len(rows):
        raise ValueError("gold set has no non-none rows; recall is "
                         "undefined and an exact-match count on all-none "
                         "gold measures no extraction")
    if gold_hash(rows) != frozen_hash:
        raise ValueError("gold set does not match frozen hash; "
                         "refusing to score a retuned set")
    tp = fp = fn = exact = fallbacks = 0
    per_class_correct = {k: 0 for k in KINDS}
    for r in rows:
        res = extract(r["line"], brain=brain, brain_id=brain_id)
        p, g = res["kind"], r["gold"]
        fallbacks += res["source"].startswith("brain_fallback")
        exact += p == g
        per_class_correct[g] += p == g
        if g != "none" and p == g:
            tp += 1
        elif p != "none" and p != g:
            fp += 1
        if g != "none" and p != g:
            fn += 1
    if brain is not None and fallbacks == len(rows):
        raise ValueError("brain made no predictions (all %d rows fell "
                         "back); refusing a declarative score under "
                         "brain_id %r" % (len(rows), brain_id))
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    if brain is None:
        attribution = "declarative"
    elif fallbacks:
        attribution = "brain+declarative_fallback"
    else:
        attribution = "brain"
    return {"n": len(rows), "exact_match": exact, "tp": tp, "fp": fp,
            "fn": fn, "fallbacks": fallbacks,
            "brain_predictions": (len(rows) - fallbacks
                                  if brain is not None else 0),
            "fallback_rate": round(fallbacks / len(rows), 4),
            "attribution": attribution,
            "precision": round(prec, 4) if prec is not None else None,
            "recall": round(rec, 4) if rec is not None else None,
            # docs/102: class balance is disclosed, not enforced; a
            # single-class 1.0 must not be quoted as general recall.
            "gold_class_counts": class_counts,
            # docs/103: aggregate recall over a skewed set hides a
            # dead class (measured: recall 0.9 with decision 0/1).
            # Per-class recall carries its denominator; an absent
            # class is None (unmeasured), never 0 or 1.
            "per_class_recall": {
                k: {"gold": class_counts[k],
                    "correct": per_class_correct[k],
                    "recall": (round(per_class_correct[k]
                                     / class_counts[k], 4)
                               if class_counts[k] else None)}
                for k in KINDS},
            "brain_id": brain_id, "frozen_hash": frozen_hash}
