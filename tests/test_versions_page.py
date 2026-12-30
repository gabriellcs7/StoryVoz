import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from versions_page import build_page

DATA = {"phrases": {
    "10": {"phrase": "Última.", "spoken": "Última.", "chosen": 1,
           "versions": [{"file": "10-1.wav", "problems": []}]},
    "2": {"phrase": "<b>Oi</b>", "spoken": "Oi", "chosen": 2,
          "versions": [{"file": "02-1.wav", "problems": ["dragging speech"]},
                       {"file": "02-2.wav", "problems": []}]},
}}


class VersionsPageTest(unittest.TestCase):
    def setUp(self):
        self.page = build_page(DATA, 'my "video"', lambda name: f"sound/{name}")

    def test_marks_the_version_in_use(self):
        self.assertIn('name="f2" value="2" checked', self.page)
        self.assertNotIn('name="f2" value="1" checked', self.page)

    def test_follows_the_script_order(self):
        self.assertLess(self.page.index("sound/02-1.wav"), self.page.index("10-1.wav"))

    def test_shows_warnings_and_escapes_the_text(self):
        self.assertIn("Warning: dragging speech", self.page)
        self.assertIn("&lt;b&gt;Oi", self.page)
        self.assertIn("my &quot;video&quot;", self.page)


if __name__ == "__main__":
    unittest.main()
