import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_package


class BuildPackageTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        build_package.build(self.folder / "storyvoz.zip")
        with zipfile.ZipFile(self.folder / "storyvoz.zip") as package:
            package.extractall(self.folder)
        self.skill = self.folder / "storyvoz"

    def test_contains_only_text_and_code(self):
        files = [a for a in self.skill.rglob("*") if a.is_file()]
        self.assertEqual({a.suffix for a in files}, {".md", ".py", ".txt"})
        self.assertLess(sum(a.stat().st_size for a in files), 500_000)

    def test_skill_links_are_in_the_package(self):
        text = (self.skill / "SKILL.md").read_text(encoding="utf-8")
        for destination in re.findall(r"\]\((?!http)([^)#]+)", text):
            self.assertTrue((self.skill / destination).is_file(), destination)

    def test_package_scripts_run_on_their_own(self):
        (self.folder / "r.txt").write_text("Oi. Tudo bem com você?", encoding="utf-8")
        for command in (["estimate_duration.py", "../r.txt"],
                        ["hard_words.py", "../r.txt"],
                        ["generate_captions.py", "../r.txt", "--duration", "5", "--output", "../l.srt"]):
            subprocess.run([sys.executable, f"scripts/{command[0]}", *command[1:]],
                           cwd=self.skill, check=True, capture_output=True)
        self.assertIn("-->", (self.folder / "l.srt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
