import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pronunciation import apply, load, save, for_libra


class PronunciationTest(unittest.TestCase):
    def test_replaces_only_whole_words(self):
        self.assertEqual(apply("IA na praia, ia.", {"IA": "i á"}), "i á na praia, i á.")

    def test_longer_expression_comes_first(self):
        dictionary = {"Voz": "vóz", "Story Voz": "Estóri Vóz"}
        self.assertEqual(apply("story voz", dictionary), "Estóri Vóz")

    def test_does_not_replace_twice(self):
        self.assertEqual(apply("a b", {"a": "b", "b": "c"}), "b c")

    def test_fixes_skill_only_for_libra_in_portuguese(self):
        self.assertEqual(apply("Conheça a Skill.", for_libra({}, "pt")), "Conheça a isquíl.")
        self.assertEqual(apply("três skills", for_libra({}, "pt")), "três isquíls")
        self.assertEqual(for_libra({}, "en"), {})
        # What the person taught takes priority over the built-in correction.
        self.assertEqual(apply("skill", for_libra({"Skill": "squiu"}, "pt")), "squiu")

    def test_saves_and_loads(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "new" / "p.json"
            self.assertEqual(load(path), {})
            save({"IA": "i á"}, path)
            self.assertEqual(load(path), {"IA": "i á"})


if __name__ == "__main__":
    unittest.main()
