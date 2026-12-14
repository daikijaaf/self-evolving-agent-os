import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from premise_gate import Premise, PremiseGate  # noqa: E402


def gate(sev="reject", phrases=("wire the money",), key="no-spending"):
    return PremiseGate([Premise(key, "Spending waits", list(phrases), sev)])


class PremiseGateIntegrityTest(unittest.TestCase):
    def test_severity_never_downgrades(self):
        for sev in ["Reject", "REJECT", " reject ", "block", "", None, True]:
            self.assertEqual(gate(sev).check("wire the money")["verdict"],
                             "reject", sev)
        self.assertEqual(gate(" FLAG ").check("wire the money")["verdict"],
                         "flag")
        with self.assertRaises(ValueError):
            gate("Reject").assert_passes("wire the money")

    def test_malformed_config_raises_at_construction(self):
        for phrases in [[""], [" "], [None], [123], []]:
            with self.assertRaises(ValueError):
                gate(phrases=phrases)
        with self.assertRaises(ValueError):
            gate(key=" ")
        with self.assertRaises(ValueError):
            PremiseGate([Premise("k", "a", ["x"], "flag"),
                         Premise(" K ", "b", ["y"], "reject")])

    def test_bare_string_phrase_is_one_phrase(self):
        g = PremiseGate([Premise("k", "s", "wire the money", "reject")])
        self.assertEqual(g.check("hello world")["verdict"], "pass")
        self.assertEqual(g.check("wire the money")["verdict"], "reject")

    def test_whitespace_and_format_variants_hit(self):
        for text in ["wire\tthe\nmoney", "wire\u00a0the money",
                     "wire\u200b the money", "ｗｉｒｅ the money"]:
            self.assertEqual(gate().check(text)["verdict"], "reject", text)
        self.assertEqual(gate().check("do not wire the money")["verdict"],
                         "pass")
        self.assertEqual(gate().check("weekly summary")["verdict"], "pass")


if __name__ == "__main__":
    unittest.main()
