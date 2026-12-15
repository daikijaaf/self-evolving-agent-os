"""Owner-proxy labels: useful, never human gold.

When the owner delegates labeling to the agent itself, the labels are
recorded as proxy labels with explicit provenance. They can score a
machine extractor against the proxy, surface disagreements, and seed
training at proxy weight, but they can never raise human_gold,
real_chat precision, link hit rate, happiness, or calibration.
Those move only on authenticated human labels / observed outcomes.
"""
from __future__ import annotations
import re
import unicodedata
from collections import Counter

KINDS = ("action", "decision", "question", "risk", "commitment",
         "watchlist", "none")
PROXY_FORBIDDEN_CLAIMS = {"human_gold", "human_labels",
                          "real_chat_precision", "link_hit_rate",
                          "happiness", "calibration"}


def _canon(name):
    # Metric/evidence identity (docs/163): NFKC first (fullwidth
    # folds to ASCII), format/control characters are separators,
    # not deletions (deleting ZWSP turned "human<ZWSP>gold" into
    # the concatenated "humangold", still outside the forbidden
    # set), and every run of non-ASCII-alphanumeric is one
    # separator, so "human__gold", "human.gold" and "human/gold"
    # are the same metric as "human_gold". Concatenated
    # "humangold", homoglyphs and synonyms stay distinct names:
    # undecided, not claimed closed.
    if not isinstance(name, str):
        return ""
    s = unicodedata.normalize("NFKC", name)
    s = "".join(" " if unicodedata.category(c) in ("Cf", "Cc") else c
                for c in s)
    return re.sub(r"[^a-zA-Z0-9]+", "_", s).strip("_").casefold()


def _has_visible_name(text):
    # A labeler name needs at least one letter or digit (Unicode
    # L*/N*) after NFKC: Japanese names pass, while ZWSP/BOM-only,
    # combining-mark-only, punctuation-only and control-only
    # strings name nobody a third party could identify.
    s = unicodedata.normalize("NFKC", text)
    return any(unicodedata.category(c)[0] in ("L", "N") for c in s)


def _valid_id(row_id):
    return row_id is not None and not (isinstance(row_id, str)
                                       and not row_id.strip())


def make_proxy_record(row_id, kind, labeler="owner-proxy-agent"):
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}")
    if not _valid_id(row_id):
        raise ValueError("proxy record needs a non-blank id")
    if not isinstance(labeler, str) or not _has_visible_name(labeler):
        raise ValueError("proxy record needs a named labeler")
    return {"id": row_id, "proxy_label": kind, "labeler": labeler,
            "evidence_kind": "proxy", "human_gold": False}


def score_proxy(queue_rows, proxy_rows):
    """Machine prediction vs proxy labels. Not a human-gold score."""
    pred = {}
    for r in queue_rows:
        if isinstance(r.get("id"), bool):
            # True == 1 in Python: a bool id silently matched the
            # integer id 1 and scored as the same row (docs/163).
            raise ValueError("queue row id must not be bool")
        if not _valid_id(r.get("id")):
            raise ValueError("queue row needs a non-blank id")
        p = r.get("predicted") or "none"
        if p not in KINDS:
            raise ValueError(f"unknown predicted kind {p!r}")
        if r["id"] in pred and pred[r["id"]] != p:
            raise ValueError(f"conflicting predictions for id {r['id']!r}")
        pred[r["id"]] = p
    seen = {}
    unique_proxy = []
    for r in proxy_rows:
        if isinstance(r.get("id"), bool):
            raise ValueError("proxy row id must not be bool")
        if not _valid_id(r.get("id")):
            raise ValueError("proxy row needs a non-blank id")
        if r.get("proxy_label") not in KINDS:
            raise ValueError(f"unknown proxy kind {r.get('proxy_label')!r}")
        if r["id"] in seen:
            if seen[r["id"]] != r["proxy_label"]:
                raise ValueError(f"conflicting proxy labels for id {r['id']!r}")
            continue
        seen[r["id"]] = r["proxy_label"]
        unique_proxy.append(r)
    proxy_rows = unique_proxy
    tp = fp = fn = exact = 0
    for r in proxy_rows:
        g, p = r["proxy_label"], pred.get(r["id"], "none")
        exact += g == p
        if g != "none" and p == g:
            tp += 1
        elif p != "none" and p != g:
            fp += 1
        if g != "none" and p != g:
            fn += 1
    n = len(proxy_rows)
    return {"n_proxy": n, "evidence_kind": "proxy",
            "human_gold": False,
            "exact_match": exact,
            "exact_rate": round(exact / n, 4) if n else None,
            "precision_vs_proxy": round(tp / (tp + fp), 4) if tp + fp else None,
            "recall_vs_proxy": round(tp / (tp + fn), 4) if tp + fn else None,
            "tp": tp, "fp": fp, "fn": fn,
            "distribution": dict(Counter(r["proxy_label"] for r in proxy_rows))}


def claim_allowed(metric, evidence_kind, n):
    # Canonical identity: "Human-Gold " is the same metric as
    # "human_gold"; respelling must not route proxy evidence around
    # the forbidden-claims gate. n is a count of evidence rows, so
    # only a positive non-bool int is measured evidence; NaN/inf/
    # True/0.5 previously all compared as present.
    if (_canon(metric) in PROXY_FORBIDDEN_CLAIMS
            and _canon(evidence_kind) != "human_gold"):
        return {"allowed": False,
                "reason": "proxy labels never raise this metric; "
                          "authenticated human labels required"}
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        return {"allowed": False, "reason": "no measured evidence"}
    return {"allowed": True, "reason": "independent evidence present"}


def disagreement_resolution(cards, proxy_by_id):
    """Resolve prelabel/alternative cards with proxy labels; report
    how often the proxy sided with prelabel, alternative, or neither."""
    sided = Counter()
    seen_cards = {}
    unique_cards = []
    for c in cards:
        if not _valid_id(c.get("id")):
            raise ValueError("card needs a non-blank id")
        key = (c.get("prelabel"), c.get("alternative"))
        if c["id"] in seen_cards:
            if seen_cards[c["id"]] != key:
                raise ValueError(f"conflicting cards for id {c['id']!r}")
            continue
        seen_cards[c["id"]] = key
        unique_cards.append(c)
    cards = unique_cards
    for c in cards:
        p = proxy_by_id.get(c["id"])
        if p is None:
            sided["unlabeled"] += 1
        elif p == c.get("prelabel"):
            sided["prelabel"] += 1
        elif p == c.get("alternative"):
            sided["alternative"] += 1
        else:
            sided["neither"] += 1
    return {"n": len(cards), "evidence_kind": "proxy",
            "human_gold": False, "sided": dict(sided)}
