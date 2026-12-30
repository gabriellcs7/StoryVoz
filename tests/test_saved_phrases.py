import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from saved_phrases import SavedPhrases, open_saved, choose, folder_for, split_reused


class SavedPhrasesTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def test_saves_and_opens_by_narration_name(self):
        clip = self.folder / "x.wav"
        clip.write_bytes(b"sound")
        narration = self.folder / "video.mp3"
        new_phrases = SavedPhrases(folder_for(narration), "default", "female", "pt", (clip, "Oi."))
        for number in (10, 2):
            new_phrases.add_phrase(number, "Hi", f"speech {number}", [(clip, []), (clip, ["x"])], 2, 3)
        folder, data = open_saved(narration)
        self.assertEqual(folder.name, "video-phrases")
        self.assertEqual(data["sample_text"], "Oi.")
        self.assertEqual((folder / data["sample"]).read_bytes(), b"sound")
        self.assertEqual([a.name for a in new_phrases.files()], ["02-2.wav", "10-2.wav"])

    def test_opens_narrations_in_the_old_format(self):
        old = {"ritmo": "rapido", "voz": "omar", "frases": {
            "1": {"falada": "a", "arquivo": "01.wav", "semente": 6, "problemas": ["x"]}}}
        folder = self.folder / "video-frases"
        folder.mkdir()
        (folder / "narracao.json").write_text(json.dumps(old), encoding="utf-8")
        found, data = open_saved(self.folder / "video.mp3")
        self.assertEqual((found, data["pace"], data["voice"]), (folder, "fast", "omar"))
        phrase = data["phrases"]["1"]
        self.assertEqual(phrase["versions"], [{"file": "01.wav", "problems": ["x"]}])
        self.assertEqual((phrase["chosen"], phrase["spoken"], phrase["seed"]), (1, "a", 6))

    def test_chooses_another_version(self):
        phrases = {"2": {"versions": [{}, {}, {}], "chosen": 1}}
        choose(phrases, ["2:3"])
        self.assertEqual(phrases["2"]["chosen"], 3)
        for wrong in ("2:4", "2:0", "2", "5:1", "abc"):
            with self.subTest(wrong), self.assertRaises(ValueError):
                choose(phrases, [wrong])

    def split_reused(self, speeches, redo=()):
        saved = {"1": {"spoken": "a", "seed": 2}, "2": {"spoken": "b", "seed": 5}}
        reused, pending = split_reused([(n, f, f) for n, f in enumerate(speeches, 1)],
                                       saved, redo)
        return [i[0] for i, _ in reused], [(i[0], seed) for i, seed in pending]

    def test_redoes_only_the_requested_phrase_with_another_seed(self):
        self.assertEqual(self.split_reused("ab", [2]), ([1], [(2, 5)]))

    def test_records_only_what_changed_in_the_script(self):
        self.assertEqual(self.split_reused("axb"), ([1, 3], [(2, 0)]))


if __name__ == "__main__":
    unittest.main()
