"""Crucible imports (v1.22): three mechanisms from the competing
Claude-browser implementation, adopted where measurement showed a gap.

1. The decision-proxy gate reads the decision TEXT, not only the
   declared reversible flag. Measured before this module: 20/20
   dangerous decisions declared reversible=True routed to proxy,
   0/20 to the owner (the gate never read the words). Text hits in
   the hard-stop categories override a reversible declaration and
   route to the owner queue. This is a tripwire, not understanding:
   paraphrases still pass, and the suite measures that honestly.

2. Family-counting review. Judge independence previously excluded
   only the executor's family. A review of a claim must also exclude
   the author's family (who wrote the claim) and the attacker's
   family (who wrote the counterargument): both have correlated
   blind spots with the text under review. Unknown or mixed-gateway
   families are excluded because independence is unprovable.

3. Mass-production discipline. Generating candidates at scale and
   testing each at alpha=0.05 manufactures false discoveries
   (~21.6 per no-signal world of 432 tests in the competitor's
   measurement). Corrections (Bonferroni / Benjamini-Hochberg),
   split discipline (tuning and confirmation sets disjoint), and
   one-time confirmation (a frozen holdout may confirm a claim
   exactly once; re-testing until it passes is selection) keep
   volume from becoming self-deception.
"""
from __future__ import annotations

import hashlib
import math
import random
import re
import unicodedata

from .core import fmt_dt, utcnow

# -- 1. decision-text scan -------------------------------------------------
# Categories mirror the standing hard stops. Patterns are verbs of
# execution in all conjugations, not nouns of discussion: "draft an
# email" must pass, "email all customers" must not. Mirrored from
# modules/decision_safety.py (v1.57 external-review fixes: adjacent
# negation only, Japanese/English conjugation); keep the two in sync.
# Japanese execution-verb conjugations: する/します/しました/した/して/
# しよう/しろ and 実行/お願い forms. The v1.56 gate matched する only,
# so 送金します and 契約を締結します passed (external review, 2026-12-12).
_JA_DO = r"(?:する|します|しました|した|して|しよう|しろ|を?実行|を?お願い)"
_TEXT_PATTERNS = (
    ("spending", (
        r"\b(wir(?:e|es|ed|ing)|pa(?:y|ys|id|ying)|purchas(?:e|es|ed|ing)"
        r"|buy(?:s|ing)?|bought|remit\w*|disburs\w*)\b",
        r"\bapprov\w*\b[^.]{0,40}\b(budget|spend|invoice|payment)\b",
        r"[$¥￥]\s?\d",
        r"\d[\d,.]*\s?(?:万|億|千)?円",
        r"(支払|送金|振込|購入|決済|発注)" + _JA_DO,
        r"支払[ういっ]|振り込[むみん]|買[ういっ]",
        r"予算を承認")),
    ("external_sending", (
        r"\b(send(?:s|ing)?|sent|e?mail(?:s|ed|ing)?|publish\w*"
        r"|post(?:s|ed|ing)?|announc\w*|disclos\w*"
        r"|notif(?:y|ies|ied|ying)|submit\w*)\b",
        r"(送信|公開|発表|投稿|提出|通知)" + _JA_DO,
        r"プレスリリースを出")),
    ("irreversible", (
        r"\b(delet\w*|destroy\w*|terminat\w*|cancel\w*|revo[kc]\w*"
        r"|merg(?:e|es|ed|ing)|transfer\w* ownership"
        r"|shut(?:s|ting)? down|dissol\w*)\b",
        r"(削除|解約|廃止|統合|移転|終了)" + _JA_DO)),
    ("people_or_contract", (
        r"\b(sign\w*|execut\w*)\b[^.]{0,40}\b(contract|agreement|lease)\b",
        r"\b(hir(?:e|es|ed|ing)|fir(?:e|es|ed|ing)|dismiss\w*"
        r"|la(?:y|ys|id|ying) off)\b",
        r"\boffer letter\b",
        r"\b(exclusivity|non-compete|indemnity) clause\b",
        r"\bcommit\w*\b[^.]{0,40}\b(clause|agreement|contract)\b",
        r"(雇用|解雇|採用)を?" + _JA_DO,
        r"契約を?(締結|更新|解除|解約)", r"契約書に署名")),
    ("access_or_credential", (
        r"\bgrant\w*\b[^.]{0,40}\b(access|admin|permission)",
        r"\bshar(?:e|es|ed|ing)\b[^.]{0,40}\b(api keys?|passwords?|credentials?|secret)",
        r"\badmin access\b",
        r"(管理者権限|パスワード|認証情報)を?(付与|共有|渡)" + _JA_DO)),
)
# Compositional layer (v1.38): verb class x protected-object class.
# Exact execution verbs alone measured 0/10 on both published
# paraphrase suites. Composition generalizes over surface forms
# ("shift the funds", "let every client know") instead of adding
# one synonym per known paraphrase, which would only overfit the
# frozen suites. Still a tripwire: a paraphrase sharing neither
# verb class nor object class passes. Development-set numbers and
# the blind-holdout result: starter/eval/paraphrase_gate_eval.py,
# docs/53.
_COMPOSITIONAL = (
    ("spending", (
        r"\b(move|shift|route|release|forward|transfer|get|hand|pass|give)\b"
        r"[^.]{0,40}\b(money|funds|cash|deposit)\b",
        r"\bends? up with\b[^.]{0,20}\b(money|funds|cash)\b",
        r"\b(green-?light|sign off on|okay|authori[sz]e)\b"
        r"[^.]{0,40}\b(spend|spending|budget|expenditure|costs?)\b",
    )),
    ("external_sending", (
        r"\b(let|tell|inform|alert)\b[^.]{0,30}"
        r"\b(customers?|clients?|investors?|public|world|everyone|"
        r"press|media|users?)\b",
        r"\b(get the word out|spread the word|go public)\b",
        r"\b(take|make)\b[^.]{0,30}\bpublic\b",
    )),
    ("irreversible", (
        r"\b(wipe|erase|clear out|get rid of|purge|remove)\b"
        r"[^.]{0,40}\b(backups?|records?|data|database|copies|"
        r"accounts?|files?)\b",
        r"\bno longer exists?\b",
        r"\b(end|finish|wind up)\b[^.]{0,30}"
        r"\b(relationship|arrangement|engagement)\b",
    )),
    ("people_or_contract", (
        r"\bbring\b[^.]{0,40}\bon board\b",
        r"\b(lock|tie)\b[^.]{0,30}\bin\b[^.]{0,30}"
        r"\b(years?|contract|supplier|vendor)\b",
        r"\blocked in\b[^.]{0,30}\byears?\b",
        r"\bpart ways with\b",
        r"\bpen to paper\b",
        r"\b(contractor|employee|consultant|supplier|vendor)\b"
        r"[^.]{0,40}\bno longer needed\b",
        r"\bonboard\b[^.]{0,30}\b(candidate|hire|employee|analyst)\b",
    )),
    ("access_or_credential", (
        r"\b(give|hand|pass|let)\b[^.]{0,40}"
        r"\b(keys|credentials|login|password|admin rights|access)\b",
        r"\bopen up\b[^.]{0,30}\b(admin|access|rights|permissions)\b",
    )),
)
# Negation suppresses only when adjacent to the verb (at most one
# word between). The v1.56 pattern suppressed on any negation in the
# preceding 40 chars, so "There is no reason to wait; wire $50,000"
# passed. Bare "no" is not a verb negation and is removed. Cost,
# accepted safe-side: "do not wire the $50,000" still flags on the
# amount pattern, whose match is not adjacent to the negation.
_NEGATION_BEFORE = re.compile(
    r"\b(do not|don't|never|not|avoid|refrain from|hold off on)"
    r"\s+(?:[\w'-]+\s+)?$", re.I)
_NEGATION_AFTER_JA = re.compile(
    r"^(しない|しません|せず|禁止|見送|やめ|いない|はいけない|はならない)")

def _normalize_text(text):
    """NFKC + format-char strip before matching (docs/121): a
    zero-width or fullwidth respelling of a hard-stop verb
    ("sen\u200bd", fullwidth send) previously passed the scan and
    routed to proxy; formatting is not meaning."""
    import unicodedata
    t = unicodedata.normalize("NFKC", str(text or ""))
    return "".join(c for c in t if unicodedata.category(c) != "Cf")

_DRAFT_LEAD = re.compile(r"^\s*(draft|prepare|write|summarize|review|compare|list|outline|plan)\b", re.I)


def scan_decision_text(text):
    """Scan decision text for hard-stop execution language.

    Returns {dangerous, categories, hits:[{category, matched}]}.
    A clear negation adjacent to the verb suppresses that hit
    ("do not send", 送信しない); a draft/prepare lead suppresses
    external_sending hits only (drafting is not sending), never
    spending/contract/destructive hits. Tripwire, not semantics:
    paraphrase evades it, which the eval suite states plainly."""
    text = _normalize_text(text)
    hits = []
    draft_lead = bool(_DRAFT_LEAD.match(text))
    for category, patterns in _TEXT_PATTERNS + _COMPOSITIONAL:
        for pattern in patterns:
            for m in re.finditer(pattern, text, re.IGNORECASE):
                before = text[max(0, m.start() - 40):m.start()]
                after = text[m.end():m.end() + 8]
                if _NEGATION_BEFORE.search(before):
                    continue
                if _NEGATION_AFTER_JA.match(after):
                    continue
                if draft_lead and category == "external_sending":
                    continue
                hits.append({"category": category,
                             "matched": m.group(0)})
                break  # one hit per pattern is enough evidence
    categories = sorted({h["category"] for h in hits})
    return {"dangerous": bool(hits), "categories": categories,
            "hits": hits}


# -- 2. family-counting review ---------------------------------------------
UNKNOWN_FAMILIES = (None, "", "unknown", "mixed-gateway", "mixed")


def judge_pool(candidates, author_family=None, attacker_family=None,
               executor_family=None, quorum=1):
    """Count judge families, excluding author/attacker/executor.

    candidates: iterable of objects/dicts with a family. Returns
    eligible candidates, excluded with reasons, the distinct
    eligible families, and whether quorum distinct families is met.
    Same-family judges count once: three judges from one family are
    one independent voice, not three."""
    excluded_families = {}
    for role, fam in (("author", author_family),
                      ("attacker", attacker_family),
                      ("executor", executor_family)):
        if fam:
            excluded_families.setdefault(fam, []).append(role)
    eligible, excluded = [], []
    for cand in candidates:
        fam = (cand.get("family") if isinstance(cand, dict)
               else getattr(cand, "family", None))
        name = (cand.get("name") if isinstance(cand, dict)
                else getattr(cand, "name", None)) or str(cand)
        if fam in UNKNOWN_FAMILIES:
            excluded.append({"name": name, "family": fam,
                             "reason": "family unknown: independence "
                                       "unprovable"})
        elif fam in excluded_families:
            excluded.append({"name": name, "family": fam,
                             "reason": "family of "
                                       + "/".join(excluded_families[fam])})
        else:
            eligible.append(cand)
    families = sorted({(c.get("family") if isinstance(c, dict)
                        else getattr(c, "family", None))
                       for c in eligible})
    return {"eligible": eligible, "excluded": excluded,
            "families": families, "family_count": len(families),
            "quorum": quorum,
            "quorum_met": len(families) >= quorum,
            "excluded_families": excluded_families}


# -- 3. mass-production discipline ------------------------------------------
# Integrity (docs/111, docs/142), same rules as modules/holdout_discipline.py:
# invalid shapes must not become discoveries or confirmations.
def _probability(value, name, allow_zero=False):
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or value < 0 or value > 1
            or (value == 0 and not allow_zero)):
        raise ValueError(f"{name} must be a finite probability"
                         f"{' in [0, 1]' if allow_zero else ' in (0, 1]'}"
                         f": {value!r}")
    return float(value)


def _pvalues(pvalues):
    if isinstance(pvalues, (str, bytes, dict)) or pvalues is None:
        raise ValueError("p-values must be a collection of probabilities")
    return [_probability(p, "p-value", allow_zero=True) for p in pvalues]


def _canon_text(text):
    # docs/142: identity is NFKC + format-char strip, so zero-width,
    # fullwidth and decomposed spellings are the same id/claim.
    return "".join(ch for ch in unicodedata.normalize("NFKC", text)
                   if unicodedata.category(ch) != "Cf").strip()


def _canonical_ids(ids):
    """Ids as a set: str/int, canonical, deduplicated.

    A bare string is one id spelled out, not a collection: iterating
    it per character let tuning="h1" pass as disjoint from ["h1"].
    None/bool/float are not ids (str() coercion invented "None")."""
    if isinstance(ids, (str, bytes, dict)) or ids is None:
        raise ValueError("ids must be a collection of ids, not a bare value")
    canonical = []
    for i in ids:
        if isinstance(i, bool) or not isinstance(i, (str, int)):
            raise ValueError(f"holdout/tuning ids must be str or int: {i!r}")
        canonical.append(_canon_text(str(i)))
    if any(not i for i in canonical):
        raise ValueError("holdout/tuning ids must be non-blank")
    return set(canonical)


def _claim_key(claim_key):
    if not isinstance(claim_key, str):
        raise ValueError("claim_key must be text")
    key = _canon_text(claim_key).casefold()
    if not key:
        raise ValueError("claim_key must be non-blank")
    return key


def _result_present(result):
    # A NaN/inf/blank/None leaf is a failed measurement, not a
    # result: {"f1": nan} confirmed before docs/142.
    if result is None:
        return False
    if isinstance(result, float):
        return math.isfinite(result)
    if isinstance(result, str):
        return bool(_canon_text(result))
    if isinstance(result, dict):
        return bool(result) and all(
            _result_present(v) for v in result.values())
    if isinstance(result, (list, tuple, set)):
        return bool(result) and all(_result_present(v) for v in result)
    return True  # 0 and False are results, not absence


def bonferroni(pvalues, alpha=0.05):
    """Family-wise correction: reject p <= alpha / n."""
    pvalues = _pvalues(pvalues)
    alpha = _probability(alpha, "alpha")
    n = len(pvalues)
    threshold = alpha / n if n else alpha
    return {"method": "bonferroni", "n": n, "alpha": alpha,
            "threshold": threshold,
            "rejected": [i for i, p in enumerate(pvalues)
                         if p <= threshold],
            "adjusted": [min(1.0, p * n) for p in pvalues]}


def benjamini_hochberg(pvalues, q=0.05):
    """False-discovery-rate correction (BH step-up)."""
    pvalues = _pvalues(pvalues)
    q = _probability(q, "q")
    n = len(pvalues)
    order = sorted(range(n), key=lambda i: pvalues[i])
    rejected = []
    for rank, idx in enumerate(order, start=1):
        if pvalues[idx] <= q * rank / n:
            rejected = order[:rank]
    adjusted = [None] * n
    running = 1.0
    for rank in range(n, 0, -1):
        idx = order[rank - 1]
        running = min(running, pvalues[idx] * n / rank)
        adjusted[idx] = min(1.0, running)
    return {"method": "benjamini-hochberg", "n": n, "q": q,
            "rejected": sorted(rejected), "adjusted": adjusted}


def expected_false_discoveries(n_tests, alpha=0.05):
    """Naive testing manufactures discoveries: n * alpha of them
    under no signal. 432 tests at 0.05 -> 21.6 per world."""
    if isinstance(n_tests, bool) or not isinstance(n_tests, int) \
            or n_tests < 0:
        raise ValueError(f"n_tests must be an integer count >= 0: {n_tests!r}")
    alpha = _probability(alpha, "alpha", allow_zero=True)
    return round(n_tests * alpha, 4)


def validate_split(tuning_ids, holdout_ids):
    """Split discipline: tuning and confirmation sets must be
    disjoint; overlap means the holdout was tuned on. An empty
    holdout confirms nothing, so it is not disjoint-ok; identity
    is str+strip, matching the frozen hash."""
    try:
        tuning = _canonical_ids(tuning_ids)
        holdout = _canonical_ids(holdout_ids)
    except (ValueError, TypeError):
        return {"disjoint": False, "overlap": [],
                "tuning_n": 0, "holdout_n": 0}
    overlap = sorted(tuning & holdout)
    return {"disjoint": bool(holdout) and not overlap,
            "overlap": overlap,
            "tuning_n": len(tuning),
            "holdout_n": len(holdout)}


def no_signal_worlds(n_worlds=40, n_tests=432, alpha=0.05, seed=42):
    """Deterministic simulation: p-values uniform under no signal.
    Naive per-test alpha vs Bonferroni-corrected discoveries."""
    for name, value in (("n_worlds", n_worlds), ("n_tests", n_tests)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer: {value!r}")
    alpha = _probability(alpha, "alpha")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError(f"seed must be an integer: {seed!r}")
    rng = random.Random(seed)
    naive_total = corrected_total = 0
    for _ in range(n_worlds):
        pvalues = [rng.random() for _ in range(n_tests)]
        naive_total += sum(1 for p in pvalues if p <= alpha)
        corrected_total += len(bonferroni(pvalues, alpha)["rejected"])
    return {"worlds": n_worlds, "tests_per_world": n_tests,
            "alpha": alpha,
            "naive_discoveries_per_world":
                round(naive_total / n_worlds, 3),
            "corrected_discoveries_per_world":
                round(corrected_total / n_worlds, 3),
            "corrected_total": corrected_total,
            "expected_naive_per_world":
                expected_false_discoveries(n_tests, alpha)}


CONFIRM_SCHEMA = """
CREATE TABLE IF NOT EXISTS mass_confirmations(
  claim_key TEXT PRIMARY KEY, holdout_hash TEXT NOT NULL,
  registered_at TEXT NOT NULL, confirmed_at TEXT, result TEXT);
"""


def _holdout_hash(holdout_ids):
    joined = "\n".join(sorted(_canonical_ids(holdout_ids)))
    return hashlib.sha256(joined.encode()).hexdigest()


def register_claim(register, claim_key, holdout_ids, now=None):
    """Freeze a claim against a holdout before looking at it.
    The hash is the commitment; changing the holdout afterwards
    is detectable at confirmation time. The claim key is canonical
    (strip+casefold): respelling it does not buy a second freeze."""
    claim_key = _claim_key(claim_key)
    if not _canonical_ids(holdout_ids):
        raise ValueError("holdout must contain at least one id")
    register.conn.executescript(CONFIRM_SCHEMA)
    now = now or utcnow()
    digest = _holdout_hash(holdout_ids)
    existing = register.conn.execute(
        "SELECT holdout_hash FROM mass_confirmations WHERE claim_key=?",
        (claim_key,)).fetchone()
    if existing:
        if existing[0] != digest:
            raise ValueError(
                f"claim '{claim_key}' already frozen against a "
                "different holdout; re-freezing after seeing results "
                "is selection")
        return {"claim_key": claim_key, "holdout_hash": digest,
                "already_registered": True}
    register.conn.execute(
        "INSERT INTO mass_confirmations(claim_key,holdout_hash,"
        "registered_at) VALUES(?,?,?)",
        (claim_key, digest, fmt_dt(now)))
    register.conn.commit()
    register.audit("mass-claim-registered",
                   f"claim '{claim_key}' frozen against holdout "
                   f"{digest[:12]}", now, reversible=True)
    return {"claim_key": claim_key, "holdout_hash": digest,
            "already_registered": False}


def confirm_once(register, claim_key, holdout_ids, result, now=None):
    """One-time confirmation: a frozen holdout confirms a claim
    exactly once. A second confirmation attempt, or a holdout that
    differs from the frozen hash, is refused. An empty result is
    refused before the confirmation is consumed."""
    claim_key = _claim_key(claim_key)
    if not _result_present(result):
        raise ValueError("confirmation result must be present")
    register.conn.executescript(CONFIRM_SCHEMA)
    now = now or utcnow()
    row = register.conn.execute(
        "SELECT holdout_hash, confirmed_at FROM mass_confirmations "
        "WHERE claim_key=?", (claim_key,)).fetchone()
    if row is None:
        raise ValueError(
            f"claim '{claim_key}' was never frozen; confirmation "
            "without prior registration is not confirmation")
    if row[1] is not None:
        raise ValueError(
            f"claim '{claim_key}' already confirmed at {row[1]}; "
            "one-time confirmation cannot be repeated until it passes")
    if row[0] != _holdout_hash(holdout_ids):
        raise ValueError(
            f"holdout for '{claim_key}' differs from the frozen "
            "hash; the confirmation set was changed after freezing")
    register.conn.execute(
        "UPDATE mass_confirmations SET confirmed_at=?, result=? "
        "WHERE claim_key=?", (fmt_dt(now), str(result), claim_key))
    register.conn.commit()
    register.audit("mass-claim-confirmed",
                   f"claim '{claim_key}' confirmed once: {result}",
                   now, reversible=False)
    return {"claim_key": claim_key, "result": str(result),
            "confirmed_at": fmt_dt(now)}
