import sys
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bundled_voices import FIRST, sample, load


class BundledVoicesTest(unittest.TestCase):
    def test_there_are_two_female_and_two_male_voices(self):
        voices = load()
        self.assertIn(FIRST, voices)
        self.assertEqual(sorted(v["gender"] for v in voices.values()),
                         ["female", "female", "male", "male"])

    def test_each_voice_has_audio_and_text(self):
        for name in load():
            with self.subTest(name):
                file, text = sample(name)
                self.assertTrue(text)
                with wave.open(str(file)) as audio:
                    self.assertEqual((audio.getnchannels(), audio.getsampwidth()), (1, 2))
                    self.assertLess(audio.getnframes() / audio.getframerate(), 20)


if __name__ == "__main__":
    unittest.main()
