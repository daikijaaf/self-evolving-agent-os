import json, os, unicodedata, unittest
from modules.declarative_extractor import (extract, extract_declarative,
                                           gold_hash, score_frozen)

EVAL = os.path.join(os.path.dirname(__file__), "..", "..",
                    "starter", "eval")


def load_synthetic():
    with open(os.path.join(EVAL, "declarative-synthetic-gold.jsonl"),
              encoding="utf-8") as f:
        rows = [json.loads(l) for l in f if l.strip()]
    with open(os.path.join(EVAL, "declarative-synthetic-manifest.json"),
              encoding="utf-8") as f:
        manifest = json.load(f)
    return rows, manifest


class TestDeclarativeExtractor(unittest.TestCase):
    def test_declarative_kinds_without_markers(self):
        self.assertEqual(extract_declarative("来週に決まった。")[0],
                         "decision")
        self.assertEqual(extract_declarative("今日は晴れている。")[0],
                         "none")

    def test_brain_valid_label_used_and_named(self):
        r = extract("anything", brain=lambda t: "risk",
                    brain_id="brain-a")
        self.assertEqual((r["kind"], r["source"], r["brain_id"]),
                         ("risk", "brain", "brain-a"))

    def test_brain_invalid_label_falls_back(self):
        r = extract("来週に決まった。", brain=lambda t: "urgent!!",
                    brain_id="brain-b")
        self.assertEqual(r["kind"], "decision")
        self.assertEqual(r["source"], "brain_fallback:invalid_label")

    def test_brain_exception_falls_back(self):
        def boom(t):
            raise RuntimeError("down")
        r = extract("今日は晴れている。", brain=boom, brain_id="brain-c")
        self.assertEqual(r["kind"], "none")
        self.assertEqual(r["source"], "brain_fallback:exception")

    def test_synthetic_frozen_set_scores_and_hash_guards(self):
        rows, manifest = load_synthetic()
        # Circularity warning: cues and this synthetic set were authored
        # together, so a perfect score checks the harness only. It is
        # not capability evidence; real gold scoring is still open.
        s = score_frozen(rows, manifest["sha256"])
        self.assertEqual(s["n"], manifest["n"])
        self.assertEqual(gold_hash(rows), manifest["sha256"])
        tampered = [dict(r) for r in rows]
        tampered[0]["gold"] = "none"
        with self.assertRaises(ValueError):
            score_frozen(tampered, manifest["sha256"])

    def test_paraphrase_without_cues_abstains_not_guesses(self):
        # Known limitation, recorded not hidden: declarative meaning
        # without a cue word abstains; a brain must cover these.
        kind, source = extract_declarative(
            "The board settled the matter yesterday.")
        self.assertEqual((kind, source),
                         ("none", "declarative_abstain"))

    def test_unnamed_brain_refused(self):
        # docs/100: measured before, an unnamed brain scored 1.0 with
        # brain_id None, unattributable under brain replaceability.
        with self.assertRaises(ValueError):
            extract("x", brain=lambda t: "risk")
        with self.assertRaises(ValueError):
            extract("x", brain=lambda t: "risk", brain_id="  ")
        rows = [{"id": "1", "line": "x", "gold": "action"}]
        with self.assertRaises(ValueError):
            score_frozen(rows, gold_hash(rows), brain=lambda t: "action")

    def test_degenerate_gold_sets_refused(self):
        # docs/100: duplicates inflated n 1->5 at precision 1.0,
        # invalid gold scored silently, empty set returned n=0.
        dup = [{"id": "1", "line": "We decided it",
                "gold": "decision"}] * 5
        bad = [{"id": "1", "line": "hello", "gold": "bogus"}]
        for rows in (dup, bad, []):
            with self.assertRaises(ValueError):
                score_frozen(rows, gold_hash(rows))

    def test_ghost_brain_attribution_refused(self):
        # docs/101: measured before, brain_id with no brain scored
        # precision/recall 1.0 under the ghost name; the declarative
        # fallback made every prediction.
        rows = [{"id": "1", "line": "We decided it", "gold": "decision"}]
        with self.assertRaises(ValueError):
            extract("x", brain_id="ghost-brain")
        with self.assertRaises(ValueError):
            score_frozen(rows, gold_hash(rows), brain_id="ghost-brain")

    def test_zero_prediction_brain_refused_partial_quantified(self):
        # docs/101: a brain that always raises or always returns an
        # invalid label scored 1.0 under its brain_id (fallbacks=n).
        # Zero brain predictions produce no score; partial fallback
        # scores as a system, with attribution quantified.
        rows = [{"id": str(i), "line": "line %d decided" % i,
                 "gold": "decision"} for i in range(4)]
        def boom(t):
            raise RuntimeError("down")
        for brain in (boom, lambda t: "bogus"):
            with self.assertRaises(ValueError):
                score_frozen(rows, gold_hash(rows), brain=brain,
                             brain_id="brain-down")
        calls = {"n": 0}
        def half(t):
            calls["n"] += 1
            return "decision" if calls["n"] <= 2 else "bogus"
        s = score_frozen(rows, gold_hash(rows), brain=half,
                         brain_id="brain-half")
        self.assertEqual((s["brain_predictions"], s["fallback_rate"],
                          s["attribution"]),
                         (2, 0.5, "brain+declarative_fallback"))
        s = score_frozen(rows, gold_hash(rows))
        self.assertEqual((s["brain_predictions"], s["attribution"]),
                         (0, "declarative"))

    def test_duplicate_lines_and_all_none_refused(self):
        # docs/102: measured before, the same line under distinct ids
        # scored n=2 precision/recall 1.0 (one observation counted
        # twice), conflicting gold on one line capped exact at 1/2
        # arbitrarily, and all-none gold returned exact 2/2 with
        # precision/recall None, quotable as a perfect score.
        dup = [{"id": "a", "line": "リスクがある", "gold": "risk"},
               {"id": "b", "line": " リスクがある ", "gold": "risk"}]
        conflict = [{"id": "a", "line": "リスクがある", "gold": "risk"},
                    {"id": "b", "line": "リスクがある", "gold": "none"}]
        all_none = [{"id": "a", "line": "hello", "gold": "none"},
                    {"id": "b", "line": "world", "gold": "none"}]
        for rows in (dup, conflict, all_none):
            with self.assertRaises(ValueError):
                score_frozen(rows, gold_hash(rows))
        # Single-class non-none still scores, but class counts are
        # disclosed so its 1.0 is not quoted as general recall.
        rows = [{"id": "a", "line": "リスクがある", "gold": "risk"},
                {"id": "b", "line": "遅延の恐れがある", "gold": "risk"}]
        s = score_frozen(rows, gold_hash(rows))
        self.assertEqual(s["gold_class_counts"]["risk"], 2)
        self.assertEqual(s["gold_class_counts"]["decision"], 0)

    def test_per_class_recall_exposes_dead_class(self):
        # docs/103: measured before, 9/9 risk + 0/1 decision scored
        # aggregate recall 0.9 with nothing showing decision was
        # dead. Per-class recall carries denominators; absent
        # classes are None (unmeasured), not 0 or 1.
        rows = [{"id": "r%d" % i, "line": "リスク%dがある" % i,
                 "gold": "risk"} for i in range(9)]
        rows.append({"id": "d0",
                     "line": "The board settled the matter yesterday.",
                     "gold": "decision"})
        s = score_frozen(rows, gold_hash(rows))
        self.assertEqual(s["recall"], 0.9)
        self.assertEqual(s["per_class_recall"]["risk"],
                         {"gold": 9, "correct": 9, "recall": 1.0})
        self.assertEqual(s["per_class_recall"]["decision"],
                         {"gold": 1, "correct": 0, "recall": 0.0})
        self.assertEqual(s["per_class_recall"]["action"],
                         {"gold": 0, "correct": 0, "recall": None})

    def test_blank_gold_line_refused(self):
        # docs/104: measured before, one blank gold-none row plus
        # one risk row scored n=2, exact 2/2, precision/recall 1.0;
        # the blank point is guaranteed by construction. Blank and
        # whitespace-only lines are refused whatever the gold label.
        for blank in ("", "   ", "\t\n"):
            for gold in ("none", "risk"):
                rows = [{"id": "a", "line": blank, "gold": gold},
                        {"id": "b", "line": "リスクがある",
                         "gold": "risk"}]
                with self.assertRaises(ValueError):
                    score_frozen(rows, gold_hash(rows))

    def test_canonically_equivalent_gold_line_refused(self):
        # docs/105: measured before, the same risk line in NFC and
        # NFD under distinct ids scored n=2, exact 2/2. Canonical
        # equivalence is the same text in different bytes.
        line = "遅延の恐れがある"
        rows = [{"id": "a", "line": line, "gold": "risk"},
                {"id": "b", "line": unicodedata.normalize("NFD", line),
                 "gold": "risk"}]
        self.assertNotEqual(rows[0]["line"], rows[1]["line"])
        with self.assertRaises(ValueError):
            score_frozen(rows, gold_hash(rows))
        # Compatibility forms are not merged: fullwidth vs ascii
        # stays a distinct line (undecided, may carry meaning).
        rows = [{"id": "a", "line": "リスクＡがある", "gold": "risk"},
                {"id": "b", "line": "リスクAがある", "gold": "risk"}]
        self.assertEqual(score_frozen(rows, gold_hash(rows))["n"], 2)

    def test_invisible_format_gold_line_refused(self):
        # docs/106: measured before, the same risk line plus ZWSP,
        # word joiner or BOM (end/mid-word/before-cue) scored n=2,
        # exact 2/2 in 9/9 shapes. Those three render nothing.
        base = "There is a risk of delay in the launch."
        for ch in ("\u200b", "\u2060", "\ufeff"):
            for pos in (len(base), 5, base.index("risk")):
                rows = [{"id": "a", "line": base, "gold": "risk"},
                        {"id": "b", "line": base[:pos] + ch + base[pos:],
                         "gold": "risk"}]
                with self.assertRaises(ValueError):
                    score_frozen(rows, gold_hash(rows))
        # ZWNJ/ZWJ/soft hyphen are not merged (undecided: script,
        # emoji and break semantics may carry label meaning).
        for ch in ("\u200c", "\u200d", "\u00ad"):
            rows = [{"id": "a", "line": base, "gold": "risk"},
                    {"id": "b", "line": base + ch, "gold": "risk"}]
            self.assertEqual(score_frozen(rows, gold_hash(rows))["n"], 2)

    def test_invisible_only_gold_line_and_nontext_refused(self):
        # docs/160: measured before, a gold-none row whose line was
        # only ZWSP (or BOM+word-joiner+space) plus one risk row
        # scored n=2, exact 2/2, precision/recall 1.0: docs/104
        # blank and docs/106 invisible-format intersected. Any
        # format-character-only line is blank, whatever the gold.
        for blank in ("\u200b", "\ufeff\u2060 ", "\u200c", "\u200d",
                      "\u00ad", " \u200b\t"):
            for gold in ("none", "risk"):
                rows = [{"id": "a", "line": blank, "gold": gold},
                        {"id": "b", "line": "リスクがある",
                         "gold": "risk"}]
                with self.assertRaises(ValueError):
                    score_frozen(rows, gold_hash(rows))
        # Visible content with format characters still scores; the
        # docs/106 undecided merge question is untouched.
        rows = [{"id": "a", "line": "リスク\u200dがある",
                 "gold": "risk"}]
        self.assertEqual(score_frozen(rows, gold_hash(rows))["n"], 1)
        # Invisible-only id / brain_id name nothing visible.
        rows = [{"id": "\u200b", "line": "リスクがある",
                 "gold": "risk"}]
        with self.assertRaises(ValueError):
            score_frozen(rows, gold_hash(rows))
        with self.assertRaises(ValueError):
            extract("x", brain=lambda t: "risk", brain_id="\u200b")
        # Non-text input is unmeasured: measured before, None read
        # as 'none' and 123/True/list crashed with AttributeError.
        for bad in (None, 123, True, ["x"], b"risk"):
            with self.assertRaises(ValueError):
                extract_declarative(bad)
            with self.assertRaises(ValueError):
                extract(bad, brain=lambda t: "risk", brain_id="b")
        # Blank/invisible-only text keeps declarative_empty, and a
        # Cf-split cue still abstains rather than rescoring frozen
        # gold under changed matching.
        self.assertEqual(extract_declarative("\u200b"),
                         ("none", "declarative_empty"))
        self.assertEqual(extract_declarative("ris\u200bk of delay"),
                         ("none", "declarative_abstain"))

if __name__ == "__main__":
    unittest.main()
