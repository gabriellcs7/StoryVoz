import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "search_voices.py"
sys.path.insert(0, str(SCRIPT.parent))
from search_voices import choose_sample, build_url, summarize


class SearchVoicesTest(unittest.TestCase):
    def test_url_ignores_empty_filters(self):
        url = build_url(locale="")
        self.assertIn("language=pt", url)
        self.assertNotIn("locale", url)
        self.assertNotIn("gender", url)

    def test_url_includes_gender(self):
        self.assertIn("gender=female", build_url(gender="female"))

    def test_summary_keeps_fields_and_drops_extras(self):
        voice = summarize({"voices": [{"name": "Voz", "extra": 1}]})[0]
        self.assertEqual(voice["name"], "Voz")
        self.assertIsNone(voice["preview_url"])
        self.assertNotIn("extra", voice)

    def test_sample_prefers_pt_br(self):
        voice = {"preview_url": "principal", "verified_languages": [
            {"language": "pt", "locale": "pt-PT", "preview_url": "portugal"},
            {"language": "pt", "locale": "pt-BR", "preview_url": "brasil"},
        ]}
        self.assertEqual(choose_sample(voice), ("brasil", "pt-BR"))

    def test_sample_accepts_other_portuguese(self):
        voice = {"verified_languages": [
            {"language": "pt", "locale": "pt-PT", "preview_url": "portugal"},
        ]}
        self.assertEqual(choose_sample(voice), ("portugal", "pt"))

    def test_sample_falls_back_to_the_main_one(self):
        voice = {"preview_url": "principal", "verified_languages": [
            {"language": "en", "preview_url": "ingles"},
            {"language": "pt", "preview_url": None},
        ]}
        self.assertEqual(choose_sample(voice), ("principal", "main"))

    def test_url_assumes_brazil_only_for_portuguese(self):
        self.assertIn("locale=pt-BR", build_url())
        for language in ("en", "es", "fr", "it"):
            url = build_url(language=language)
            self.assertIn(f"language={language}", url)
            self.assertNotIn("locale", url)

    def test_sample_follows_the_chosen_language(self):
        voice = {"preview_url": "principal", "verified_languages": [
            {"language": "pt", "locale": "pt-BR", "preview_url": "brasil"},
            {"language": "es", "locale": "es-MX", "preview_url": "mexico"},
        ]}
        self.assertEqual(choose_sample(voice, "es"), ("mexico", "es"))
        self.assertEqual(choose_sample(voice, "es", "es-MX"), ("mexico", "es-MX"))
        self.assertEqual(choose_sample(voice, "it"), ("principal", "main"))

    def test_count_out_of_range(self):
        for value in ("0", "101"):
            with self.subTest(count=value):
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), "--limit", value],
                    capture_output=True, text=True, encoding="utf-8",
                )
                self.assertEqual(result.returncode, 2)
                self.assertIn("between 1 and 100", result.stderr)


if __name__ == "__main__":
    unittest.main()
