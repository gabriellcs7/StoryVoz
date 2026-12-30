import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from volume import adjust, parse_loudness, build_filter

OUTPUT = """[Parsed_loudnorm_0 @ 000]
{
    "input_i" : "-23.10",
    "input_tp" : "-4.20",
    "input_lra" : "3.00",
    "input_thresh" : "-33.20",
    "target_offset" : "0.10"
}
"""


class VolumeTest(unittest.TestCase):
    def test_reads_the_measured_volume(self):
        self.assertEqual(parse_loudness(OUTPUT), -23.1)

    def test_silent_audio_or_unexpected_output(self):
        with self.assertRaisesRegex(ValueError, "silent"):
            parse_loudness(OUTPUT.replace("-23.10", "-inf"))
        with self.assertRaises(ValueError):
            parse_loudness("nothing")

    def test_makes_up_for_what_the_limiter_took(self):
        with mock.patch("volume.measure", side_effect=[-22, -15, -14.1]), \
                mock.patch("volume.subprocess.run") as ffmpeg:
            self.assertEqual(adjust("a.wav", "b.mp3"), (-22, -14.1))
        self.assertIn(build_filter(9), ffmpeg.call_args.args[0])

    def test_does_not_boost_too_much(self):
        with mock.patch("volume.measure", side_effect=[-22, -20, -18, -18]), \
                mock.patch("volume.subprocess.run") as ffmpeg:
            adjust("a.wav", "b.mp3")
        self.assertIn(build_filter(11), ffmpeg.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
