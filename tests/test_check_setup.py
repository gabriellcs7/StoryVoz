import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_setup


class CheckSetupTest(unittest.TestCase):
    def test_every_use_has_known_items(self):
        for _, items in check_setup.USES.values():
            self.assertLessEqual(set(items), set(check_setup.ITEMS))

    def test_report_says_what_is_missing(self):
        lines, all_ready = check_setup.build_report(
            ["captions"], {"ffmpeg": (False, "install it with: x")})
        self.assertFalse(all_ready)
        self.assertIn("MISSING  Captions synced with the audio: ffmpeg", lines)
        self.assertIn("[ ] ffmpeg: install it with: x", lines)
        self.assertTrue(check_setup.build_report(["captions"], {"ffmpeg": (True, "ok")})[1])

    def test_closed_program_is_not_reported_as_missing(self):
        results = {"ffmpeg": (True, "ok"), "Transcriber (faster-whisper)": (True, "ok"),
                   "Voice Studio": (False, check_setup.CLOSED)}
        lines, all_ready = check_setup.build_report(["voicestudio"], results)
        self.assertFalse(all_ready)
        self.assertTrue(lines[0].startswith("OPEN"))
        results["ffmpeg"] = (False, "instale")
        self.assertTrue(check_setup.build_report(["voicestudio"], results)[0][0]
                        .startswith("MISSING"))

    def test_never_shows_the_key(self):
        with mock.patch.dict(os.environ, {"ELEVENLABS_API_KEY": "secret-123"}):
            ready, detail = check_setup.check_key("ELEVENLABS_API_KEY", "x")
        self.assertTrue(ready)
        self.assertNotIn("secret", detail)

    def test_tells_closed_from_not_installed(self):
        with mock.patch("check_setup.voicestudio.is_open", return_value=False):
            with mock.patch("check_setup.voice_studio_folder", return_value=Path(".")):
                self.assertIn("closed", check_setup.check_voice_studio()[1])
            with mock.patch("check_setup.voice_studio_folder", return_value=None), \
                    mock.patch("check_setup.shutil.disk_usage", return_value=mock.Mock(free=3e9)):
                warning = check_setup.check_voice_studio()[1]
        self.assertIn("5 to 10 GB", warning)
        self.assertIn("free up space", warning)


if __name__ == "__main__":
    unittest.main()
