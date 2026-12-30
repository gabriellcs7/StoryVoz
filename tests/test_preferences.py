import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from preferences import load, parse, save


class PreferencesTest(unittest.TestCase):
    def test_saves_and_reads(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "new" / "preferences.json"
            self.assertEqual(load(path), {})
            save({"voice": "Locução"}, path)
            self.assertEqual(load(path), {"voice": "Locução"})

    def test_reads_what_was_saved_in_portuguese(self):
        with tempfile.TemporaryDirectory() as folder:
            old = {"voz": "feminina-jovem", "ritmo": "rapido", "comercial": "não", "tom": "leve"}
            save(old, Path(folder) / "preferencias.json")
            self.assertEqual(load(Path(folder) / "preferences.json"), {
                "voice": "young-female", "pace": "fast", "commercial": "no", "tone": "leve"})

    def test_parses_field_and_value(self):
        self.assertEqual(parse("voice=Minha Voz"), ("voice", "Minha Voz"))
        self.assertEqual(parse("commercial=No"), ("commercial", "no"))
        self.assertEqual(parse("pace=Fast"), ("pace", "fast"))

    def test_refuses_invalid_values(self):
        for item in ("password=123", "voice", "voice=", "language=german", "duration=short", "duration=0"):
            with self.subTest(item), self.assertRaises(ValueError):
                parse(item)


if __name__ == "__main__":
    unittest.main()
