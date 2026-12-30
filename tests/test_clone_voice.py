import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from clone_voice import recording_problem
from voicestudio import build_form


class CloneVoiceTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def recording(self, seconds):
        path = self.folder / "voice.wav"
        with wave.open(str(path), "wb") as audio:
            audio.setparams((1, 2, 8000, 0, "NONE", ""))
            audio.writeframes(b"\0\0" * 8000 * seconds)
        return path

    def test_accepts_a_good_duration(self):
        self.assertIsNone(recording_problem(self.recording(15)))

    def test_refuses_short_long_and_missing(self):
        self.assertIn("10 to 20", recording_problem(self.recording(2)))
        self.assertIn("10 to 20", recording_problem(self.recording(30)))
        self.assertIsNotNone(recording_problem(self.folder / "missing.wav"))

    def test_measures_m4a_with_ffprobe(self):
        path = self.folder / "voice.m4a"
        path.write_bytes(b"x")
        response = subprocess.CompletedProcess([], 0, stdout="45.2\n")
        with mock.patch("clone_voice.subprocess.run", return_value=response):
            self.assertIn("45s", recording_problem(path))
        with mock.patch("clone_voice.subprocess.run", side_effect=FileNotFoundError):
            self.assertIsNone(recording_problem(path))

    def test_form_carries_fields_and_audio(self):
        body, headers = build_form({"name": "My Voice"}, self.recording(10))
        self.assertIn(b"My Voice", body)
        self.assertIn(b'name="ref_audio"', body)
        self.assertIn("boundary=", headers["Content-Type"])


if __name__ == "__main__":
    unittest.main()
