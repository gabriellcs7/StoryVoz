import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from estimate_duration import adjustment_for_target, pluralize, estimate, estimate_speech


class EstimateDurationTest(unittest.TestCase):
    def test_one_minute_at_normal_pace(self):
        self.assertEqual(estimate("oi " * 150), (150, 60))

    def test_fast_pace_is_shorter(self):
        text = "oi " * 100
        self.assertLess(estimate(text, "fast")[1], estimate(text, "slow")[1])

    def test_empty_script(self):
        self.assertEqual(estimate(""), (0, 0))

    def test_target_asks_to_cut_or_add(self):
        self.assertEqual(adjustment_for_target(100, 30), -25)
        self.assertEqual(adjustment_for_target(50, 30), 25)
        self.assertEqual(adjustment_for_target(75, 30), 0)

    def test_short_speech_counts_syllables_and_pauses(self):
        self.assertAlmostEqual(estimate_speech("Oi, tudo bem?"), 4 / 5.2 + 0.15)
        self.assertLess(estimate_speech("Tudo bem?", "fast"), estimate_speech("Tudo bem?"))

    def test_singular_and_plural(self):
        self.assertEqual(pluralize(1), "1 word")
        self.assertEqual(pluralize(2), "2 words")
        self.assertEqual(pluralize(1, "second"), "1 second")


if __name__ == "__main__":
    unittest.main()
