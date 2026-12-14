"""Human-gold labeling workflow. Stdlib only.

Closes the real-chat measurement gap: blind-label real lines (the
machine prediction is hidden until after you label), measure
inter-rater agreement, export gold JSONL for precision/recall scoring.

Input JSONL, one per line: {"id": ..., "line": "...", "predicted": "action"|null}
Kinds: action decision question risk commitment watchlist none

    python3 human_gold.py label queue.jsonl gold-alice.jsonl   # interactive, blind
    python3 human_gold.py agreement gold-alice.jsonl gold-bob.jsonl
    python3 human_gold.py score queue.jsonl gold-alice.jsonl   # P/R vs prediction
    python3 human_gold.py export gold-alice.jsonl gold.jsonl   # clean gold set

Privacy: run on your own machine; lines never leave it. Label a
time-forward sample (newest first) so tuning cannot leak into gold.
"""
from __future__ import annotations
import json, sys
from collections import Counter

KINDS = ("action", "decision", "question", "risk", "commitment", "watchlist", "none")


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def _id_key(value, who):
    """Typed id identity: True must not collide with 1, "1" not with 1,
    and unhashable/blank ids are data errors, not silent non-matches."""
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError(f"{who}: id {value!r} is not a str/int id")
    if isinstance(value, str) and not value.strip():
        raise ValueError(f"{who}: blank id")
    return (type(value).__name__, value)


def _row(r, who):
    if not isinstance(r, dict) or "id" not in r:
        raise ValueError(f"{who}: row {r!r} has no id")
    return _id_key(r["id"], who)


def blind_queue(queue, already_labeled_ids):
    """Unlabeled items with predictions stripped: blind means blind.

    Duplicate queue ids refuse: labeling the same line twice would
    mint two gold rows from one human judgment (docs/125)."""
    done = {_id_key(i, "labeled") for i in already_labeled_ids}
    seen, out = set(), []
    for r in queue:
        key = _row(r, "queue")
        if key in seen:
            raise ValueError(f"queue: duplicate id {r['id']!r}")
        seen.add(key)
        if "line" not in r:
            raise ValueError(f"queue: id {r['id']!r} has no line")
        if key not in done:
            out.append({"id": r["id"], "line": r["line"]})
    return out


def label_interactive(queue_path, out_path, input_fn=input, print_fn=print):
    queue = load_jsonl(queue_path)
    done = []
    try:
        done = load_jsonl(out_path)
    except FileNotFoundError:
        pass
    _rater_map(done, "existing gold")  # refuse dup/invalid prior gold
    todo = blind_queue(queue, {r["id"] for r in done})
    print_fn(f"{len(todo)} to label. Kinds: {' '.join(KINDS)} (q to stop)")
    for item in todo:
        print_fn(f"\n{item['line']}")
        while True:
            ans = input_fn("kind> ").strip().lower()
            if ans == "q":
                write_jsonl(out_path, done)
                return done
            if ans in KINDS:
                break
            print_fn(f"one of: {' '.join(KINDS)}")
        done.append({"id": item["id"], "line": item["line"], "gold": ans})
        write_jsonl(out_path, done)  # save every label; crash-safe
    return done


def _rater_map(rows, who):
    out = {}
    for r in rows:
        key = _row(r, who)
        if key in out:
            raise ValueError(f"{who}: duplicate id {r['id']!r}")
        if r.get("gold") not in KINDS:
            raise ValueError(f"{who}: gold {r.get('gold')!r} not in KINDS")
        out[key] = (r["id"], r["gold"])
    return out


def agreement(a_rows, b_rows):
    """Percent agreement + Cohen's kappa on shared ids.

    Refuses shapes that claim kappa 1.0 without evidence (docs/108):
    duplicate ids (last-wins overwrite), labels outside KINDS (the
    chance term only spans KINDS, so invalid labels inflate kappa),
    and single-class shared sets (pe == 1: kappa is undefined, not
    perfect; reported as None). Coverage counts are always returned
    so a cherry-picked overlap cannot hide behind shared alone.
    """
    a = _rater_map(a_rows, "a")
    b = _rater_map(b_rows, "b")
    shared = sorted(set(a) & set(b), key=repr)  # mixed str/int ids
    coverage = {"shared": len(shared), "a_only": len(a) - len(shared),
                "b_only": len(b) - len(shared)}
    if not shared:
        return coverage
    agree = sum(a[i][1] == b[i][1] for i in shared)
    po = agree / len(shared)
    ca = Counter(a[i][1] for i in shared)
    cb = Counter(b[i][1] for i in shared)
    pe = sum(ca[k] / len(shared) * cb[k] / len(shared) for k in KINDS)
    kappa = (po - pe) / (1 - pe) if pe < 1 else None
    return {**coverage, "agreement": round(po, 4),
            "cohens_kappa": round(kappa, 4) if kappa is not None else None,
            "disagreements": [a[i][0] for i in shared
                              if a[i][1] != b[i][1]]}


def score(queue_rows, gold_rows):
    """Precision/recall of machine predictions against human gold.
    'none' gold = not extractable; predicted null = abstained.

    Refuses shapes that mint evidence (docs/125): duplicate gold ids
    (one judgment counted n times), duplicate queue ids (last-wins
    prediction), labels outside KINDS on either side, and gold ids
    absent from the queue (a data mismatch, not an abstention)."""
    pred = {}
    for r in queue_rows:
        key = _row(r, "queue")
        if key in pred:
            raise ValueError(f"queue: duplicate id {r['id']!r}")
        p = r.get("predicted")
        if p is not None and p not in KINDS:
            raise ValueError(f"queue: predicted {p!r} not in KINDS")
        pred[key] = p or "none"
    gold = _rater_map(gold_rows, "gold")
    missing = [v[0] for k, v in gold.items() if k not in pred]
    if missing:
        raise ValueError(f"gold ids not in queue: {missing!r}")
    tp = fp = fn = exact = 0
    for key, (_id, g) in gold.items():
        p = pred[key]
        exact += g == p
        if g != "none" and p == g:
            tp += 1
        elif p != "none" and p != g:
            fp += 1
        if g != "none" and p != g:
            fn += 1
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    return {"n_gold": len(gold), "exact_match": exact,
            "precision": round(prec, 4) if prec is not None else None,
            "recall": round(rec, 4) if rec is not None else None,
            "tp": tp, "fp": fp, "fn": fn}


def export_rows(rows):
    """Clean gold set; refuses duplicate ids / invalid kinds so a
    bogus row cannot be laundered into gold by exporting it."""
    _rater_map(rows, "export")
    out = []
    for r in rows:
        if "line" not in r:
            raise ValueError(f"export: id {r['id']!r} has no line")
        out.append({"id": r["id"], "line": r["line"], "kind": r["gold"]})
    return out


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "label":
        label_interactive(argv[2], argv[3])
    elif cmd == "agreement":
        print(json.dumps(agreement(load_jsonl(argv[2]), load_jsonl(argv[3])), indent=1))
    elif cmd == "score":
        print(json.dumps(score(load_jsonl(argv[2]), load_jsonl(argv[3])), indent=1))
    elif cmd == "export":
        rows = export_rows(load_jsonl(argv[2]))
        write_jsonl(argv[3], rows)
        print(f"exported {len(rows)} gold rows to {argv[3]}")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
