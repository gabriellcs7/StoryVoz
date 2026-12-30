import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from generate_captions import split_blocks, format_time, build_srt


class CaptionsTest(unittest.TestCase):
    def test_does_not_join_phrases(self):
        self.assertEqual(split_blocks("Um dois. Três quatro cinco!", 2),
                         ["Um dois.", "Três quatro", "cinco!"])

    def test_leaves_no_word_alone(self):
        self.assertEqual(split_blocks("a b c d e f g", 6), ["a b c d", "e f g"])

    def test_time_format(self):
        self.assertEqual(format_time(3661.5), "01:01:01,500")

    def test_last_caption_ends_at_the_duration(self):
        srt = build_srt("um dois três quatro", 8, 2)
        self.assertIn("00:00:00,000 --> 00:00:04,000", srt)
        self.assertIn("00:00:04,000 --> 00:00:08,000", srt)


if __name__ == "__main__":
    unittest.main()
