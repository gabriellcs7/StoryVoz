import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from sync import parse_silences, times, speech_segments


class SyncTest(unittest.TestCase):
    def test_reads_the_ffmpeg_output(self):
        output = ("  Duration: 00:00:10.00, start: 0\n"
                  "silence_start: 0\nsilence_end: 0.5 | silence_duration: 0.5\n"
                  "silence_start: 9\n")
        self.assertEqual(parse_silences(output), (10.0, [(0.0, 0.5), (9.0, 10.0)]))

    def test_removes_the_silences(self):
        self.assertEqual(speech_segments(10, [(0, 1), (4, 5), (9, 10)]), [(1, 4), (5, 9)])

    def test_phrase_ends_at_the_pause(self):
        result = times(["Uma frase.", "Outra frase maior aqui."], 10, [(4, 5)])
        self.assertEqual([tuple(round(x, 2) for x in pair) for pair in result],
                         [(0.0, 4.0), (5.0, 10.0)])

    def test_without_pauses_splits_the_time(self):
        result = times(["abcd", "abcd"], 8, [])
        self.assertEqual(result, [(0.0, 4.0), (4.0, 8.0)])

    def test_silent_audio(self):
        self.assertEqual(times(["a"], 5, [(0, 5)]), [])


if __name__ == "__main__":
    unittest.main()
