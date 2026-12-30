import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from comparison_page import build_page


class ComparisonPageTest(unittest.TestCase):
    def test_shows_a_player(self):
        page = build_page([{"name": "Voice", "preview_url": "https://example.test/a.mp3"}])
        self.assertIn('src="https://example.test/a.mp3"', page)

    def test_escapes_text_and_refuses_odd_links(self):
        page = build_page([{"name": "<script>", "preview_url": "javascript:alert(1)"}])
        self.assertNotIn("<script>", page)
        self.assertNotIn("javascript:", page)
        self.assertIn("No sample.", page)


if __name__ == "__main__":
    unittest.main()
