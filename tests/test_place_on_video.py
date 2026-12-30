import array
import math
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import place_on_video as cv
import saved_phrases

RATE = 24000


def tone(path, seconds, frequency=440, volume=8000):
    samples = array.array("h", (int(volume * math.sin(2 * math.pi * frequency * n / RATE))
                                for n in range(int(seconds * RATE))))
    with wave.open(str(path), "wb") as audio:
        audio.setparams((1, 2, RATE, 0, "NONE", ""))
        audio.writeframes(samples.tobytes())


class PlaceOnVideoTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def test_finds_lines_that_do_not_fit(self):
        overflows = cv.find_overflows([0, 2, 5], [2, 3.5, 1], 5.5)
        self.assertEqual(overflows, [(2, 0.5, 3), (3, 0.5, 0.5)])

    def test_each_line_starts_at_its_exact_time(self):
        speech, track = self.folder / "speech.wav", self.folder / "track.wav"
        tone(speech, 0.5)
        cv.build_track([speech, speech], [0.25, 2], 3, track)
        samples, rate = cv.read_wav(track)
        self.assertEqual(len(samples), 3 * rate)
        loud = [n / rate for n, value in enumerate(samples) if abs(value) > 500]
        self.assertAlmostEqual(loud[0], 0.25, delta=0.002)
        self.assertAlmostEqual(min(t for t in loud if t > 1), 2, delta=0.002)
        self.assertAlmostEqual(loud[-1], 2.5, delta=0.002)

    def build_items(self, sound, times="[0:00.5] Oi.\n[0:02] Tchau.\n"):
        video, text = self.folder / "v.mp4", self.folder / "r.txt"
        source = ["-f", "lavfi", "-i", "sine=200:d=4"] if sound else []
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=blue:s=64x64:d=4:r=10",
                        *source, "-pix_fmt", "yuv420p", str(video)], check=True)
        text.write_text(times, encoding="utf-8")
        tone(self.folder / "speech.wav", 0.8)
        saved = saved_phrases.SavedPhrases(self.folder / "n-phrases", "x", "male", "pt")
        for number, phrase in enumerate(("Oi.", "Tchau."), 1):
            saved.add_phrase(number, phrase, phrase, [(self.folder / "speech.wav", [])], 1, 1)
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts/place_on_video.py"), str(video), str(text),
             str(self.folder / "n.mp3"), "--output", str(self.folder / "new.mp4"),
             "--captions", str(self.folder / "l.srt")],
            capture_output=True, text=True, encoding="utf-8")

    @unittest.skipUnless(shutil.which("ffmpeg"), "precisa do ffmpeg")
    def test_creates_the_video_with_and_without_original_sound(self):
        for sound in (True, False):
            with self.subTest(sound=sound):
                self.setUp()
                result = self.build_items(sound)
                self.assertEqual(result.returncode, 0, result.stderr)
                duration, has_sound = cv.inspect_video(self.folder / "new.mp4")
                self.assertAlmostEqual(duration, 4, delta=0.1)
                self.assertTrue(has_sound)
                self.assertIn("00:00:02,", (self.folder / "l.srt").read_text(encoding="utf-8"))

    @unittest.skipUnless(shutil.which("ffmpeg"), "precisa do ffmpeg")
    def test_does_not_create_the_video_if_a_line_does_not_fit(self):
        result = self.build_items(False, "[0:00.5] Oi.\n[0:01] Tchau.\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("1. 0.3s too long: Oi.", result.stdout)
        self.assertFalse((self.folder / "new.mp4").exists())


if __name__ == "__main__":
    unittest.main()
