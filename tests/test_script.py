import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from script import decode, read, split_times


class ScriptTest(unittest.TestCase):
    def test_accepts_windows_encodings(self):
        for encoding in ("utf-8", "utf-8-sig", "utf-16", "cp1252"):
            with self.subTest(encoding):
                self.assertEqual(decode("narração".encode(encoding)), "narração")

    def test_splits_times_from_lines(self):
        self.assertEqual(split_times("[0:00] Oi.\n\n[0:03.5] Tudo bem?\n[1:02:03] Tchau."),
                         ("Oi.\nTudo bem?\nTchau.", [0, 3.5, 3723]))
        # A clock time inside the speech is not a mark.
        self.assertEqual(split_times("10:30 da manhã."), ("10:30 da manhã.", None))

    def test_refuses_incomplete_or_unordered_times(self):
        for text in ("[0:00] Oi.\nSem tempo.", "[0:05] Oi.\n[0:03] Tchau.", "[0:00]"):
            with self.subTest(text), self.assertRaises(ValueError):
                split_times(text)

    def test_missing_or_empty_file_gives_a_clear_message(self):
        with tempfile.TemporaryDirectory() as folder:
            empty_file = Path(folder) / "empty.txt"
            empty_file.write_text(" \n")
            with self.assertRaisesRegex(SystemExit, "empty"):
                read(empty_file)
            with self.assertRaisesRegex(SystemExit, "open"):
                read(Path(folder) / "missing.txt")


if __name__ == "__main__":
    unittest.main()
