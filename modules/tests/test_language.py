import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import language
from language import detect_language, has_negation, register_check

class T(unittest.TestCase):
    def test_detect(self):
        self.assertEqual(detect_language("予算を確認してください")[0], "ja")
        self.assertEqual(detect_language("يرجى مراجعة الميزانية")[0], "ar")
        self.assertEqual(detect_language("请检查预算")[0], "zh")
        self.assertEqual(detect_language("Merci de vérifier le budget avec nous")[0], "fr")
        self.assertEqual(detect_language("Gracias por revisar el presupuesto con nosotros")[0], "es")
        self.assertEqual(detect_language("Please review the budget with us")[0], "en")
    def test_tunisian_marker(self):
        self.assertIn("tunisian", detect_language("شنوة هذا برشا")[2])
    def test_negation(self):
        self.assertTrue(has_negation("送信しないでください"))
        self.assertTrue(has_negation("Do not send this"))
        self.assertFalse(has_negation("Please send this"))
    def test_register(self):
        self.assertIn("ja-plain-form-in-business", register_check("これは決定だ。"))
        self.assertIn("ja-em-dash-ai-feel", register_check("確認です—お願いします"))
        self.assertEqual(register_check("ご確認いただけますか。"), [])
        self.assertIn("ar-tunisian-dialect-in-business-msa-expected",
                      register_check("شنوة هذا برشا"))

class Integrity(unittest.TestCase):
    def test_respelled_lang_target_cannot_switch_off(self):
        self.assertTrue(has_negation("送信しないでください", lang="JA"))
        self.assertTrue(has_negation("送信しないでください", lang="ｊａ"))
        self.assertTrue(has_negation("送信しないでください", lang="j\u200ba"))
        self.assertIn("ja-plain-form-in-business",
                      register_check("これは決定だ。", lang=" JA "))
        self.assertIn("ja-plain-form-in-business",
                      register_check("これは決定だ。", target="Business"))
        self.assertIn("ja-keigo-markers-absent",
                      register_check("確認です。", target="KEIGO"))
    def test_unknown_and_blank_never_clean(self):
        self.assertTrue(has_negation("Please send", lang="xx"))
        self.assertEqual(register_check("これは決定だ。", lang="xx"),
                         ["unknown-language-unmeasured"])
        self.assertEqual(detect_language(""), ("und", 0.0, "no-text-unmeasured"))
        self.assertEqual(detect_language("   ")[0], "und")
        for bad in (None, 123, True):
            with self.assertRaises(TypeError):
                detect_language(bad)
            with self.assertRaises(TypeError):
                register_check(bad)
        with self.assertRaises(ValueError):
            has_negation("")
        with self.assertRaises(ValueError):
            register_check("  ")
    def test_format_evasion_and_false_positive(self):
        self.assertTrue(has_negation("Ｄｏ ｎｏｔ send"))
        self.assertIn("en-casual-in-business", register_check("h\u200bey team"))
        self.assertIn("ja-plain-form-in-business",
                      register_check("これは決定だ\u200b。"))
        self.assertFalse(has_negation("Whenever you are ready, send it"))
        self.assertTrue(has_negation("Never send this"))
    def test_registries_read_only(self):
        with self.assertRaises(TypeError):
            language.NEGATION["ja"] = ()
        with self.assertRaises(AttributeError):
            language.TUNISIAN_MARKERS.clear()
if __name__ == "__main__":
    unittest.main()
