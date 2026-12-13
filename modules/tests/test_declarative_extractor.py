import json, os, unittest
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

if __name__ == "__main__":
    unittest.main()
