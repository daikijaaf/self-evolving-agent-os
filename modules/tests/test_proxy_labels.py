import sys, os, math, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from proxy_labels import (make_proxy_record, score_proxy, claim_allowed,
                          disagreement_resolution)

class TestProxyLabels(unittest.TestCase):
    def test_proxy_record_not_human_gold(self):
        r = make_proxy_record("x", "action")
        self.assertFalse(r["human_gold"])
        self.assertEqual(r["evidence_kind"], "proxy")

    def test_proxy_cannot_raise_human_metrics(self):
        for m in ("human_gold", "real_chat_precision", "calibration"):
            self.assertFalse(claim_allowed(m, "proxy", 10000)["allowed"])
        self.assertTrue(claim_allowed("human_gold", "human_gold", 100)["allowed"])

    def test_score_vs_proxy(self):
        q = [{"id": "a", "predicted": None}, {"id": "b", "predicted": "action"}]
        p = [make_proxy_record("a", "none"), make_proxy_record("b", "action")]
        s = score_proxy(q, p)
        self.assertEqual(s["exact_match"], 2)
        self.assertEqual(s["recall_vs_proxy"], 1.0)
        self.assertFalse(s["human_gold"])

    def test_disagreement_resolution(self):
        cards = [{"id": "a", "prelabel": "decision", "alternative": "action"},
                 {"id": "b", "prelabel": "risk", "alternative": "watchlist"}]
        r = disagreement_resolution(cards, {"a": "decision", "b": "action"})
        self.assertEqual(r["sided"], {"prelabel": 1, "neither": 1})

    def test_respelling_and_unmeasured_n_do_not_raise(self):
        for m in ("Human_Gold", " human_gold ", "human-gold",
                  "REAL CHAT PRECISION"):
            self.assertFalse(claim_allowed(m, "proxy", 100)["allowed"], m)
        for n in (math.nan, math.inf, True, 0.5, 0, "100", None):
            self.assertFalse(
                claim_allowed("human_gold", "human_gold", n)["allowed"], n)
        self.assertTrue(claim_allowed("human_gold", " Human-Gold ", 3)["allowed"])

    def test_duplicates_do_not_inflate_and_conflicts_raise(self):
        q = [{"id": "a", "predicted": "action"}]
        s = score_proxy(q, [make_proxy_record("a", "action")] * 5)
        self.assertEqual((s["n_proxy"], s["tp"]), (1, 1))
        with self.assertRaises(ValueError):
            score_proxy(q, [make_proxy_record("a", "action"),
                            make_proxy_record("a", "risk")])
        with self.assertRaises(ValueError):
            score_proxy([{"id": "a", "predicted": "bogus"}],
                        [make_proxy_record("a", "action")])
        with self.assertRaises(ValueError):
            make_proxy_record("", "action")
        r = disagreement_resolution(
            [{"id": "a", "prelabel": "risk", "alternative": "action"}] * 3,
            {"a": "risk"})
        self.assertEqual(r["n"], 1)

    def test_separator_and_invisible_respelling_do_not_raise(self):
        # docs/163: every non-alphanumeric run is one separator and
        # format/control chars separate instead of deleting.
        for m in ("human__gold", "human.gold", "human/gold",
                  "human\u200bgold", "human\u00adgold",
                  "human\ufeffgold", "ｈｕｍａｎ＿ｇｏｌｄ",
                  "human\x00gold", "real.chat.precision"):
            self.assertFalse(claim_allowed(m, "proxy", 100)["allowed"], m)
        # Concatenated/synonym names stay distinct: undecided.
        self.assertTrue(claim_allowed("humangold", "proxy", 100)["allowed"])

    def test_labeler_needs_visible_name_and_bool_id_refused(self):
        for labeler in ("\u200b\ufeff", "\u0301", "---", "\x00\x01"):
            with self.assertRaises(ValueError):
                make_proxy_record("a", "action", labeler=labeler)
        r = make_proxy_record("a", "action", labeler="ジェフラ")
        self.assertEqual(r["labeler"], "ジェフラ")
        with self.assertRaises(ValueError):
            score_proxy([{"id": 1, "predicted": "action"}],
                        [{"id": True, "proxy_label": "action"}])
        with self.assertRaises(ValueError):
            score_proxy([{"id": True, "predicted": "action"}],
                        [{"id": 1, "proxy_label": "action"}])
        s = score_proxy([{"id": 1, "predicted": "action"},
                         {"id": "1", "predicted": "risk"}],
                        [{"id": 1, "proxy_label": "action"},
                         {"id": "1", "proxy_label": "risk"}])
        self.assertEqual(s["exact_match"], 2)

if __name__ == "__main__":
    unittest.main()
