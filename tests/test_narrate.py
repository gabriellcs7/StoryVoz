import array
import sys
import tempfile
import time
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from narrate import (SAMPLE_TEXT, compute_speed, join_clips, level, narrate_phrases,
                     request_with_sample, split_phrases, trim)


class NarrateTest(unittest.TestCase):
    def test_question_goes_with_its_answer(self):
        self.assertEqual(split_phrases("Quer testar? Comente voz. Até logo."),
                         ["Quer testar? Comente voz.", "Até logo."])

    def test_spanish_punctuation(self):
        self.assertEqual(split_phrases("Hola a todos. ¿Quieres probar? Comenta."),
                         ["Hola a todos.", "¿Quieres probar? Comenta."])

    def test_does_not_split_acronyms(self):
        self.assertEqual(split_phrases("Qual voz de I.A. eu uso?"),
                         ["Qual voz de I.A. eu uso?"])

    def narrate_simulated(self, scores, minimum=2):
        """Simulates the narration: `scores` has, for each phrase, the score of each version."""
        recorded, done = [], []

        def record(phrase, attempt):
            recorded.append((phrase, attempt))
            return (phrase, attempt)

        def evaluate(phrase, file):
            score = scores[phrase][file[1] - 1]
            return score, [] if score >= 0.9 else ["defeito"]

        narrate_phrases(list(scores), record, evaluate, minimum, 4,
                        lambda phrase, versions, chosen: done.append(
                          (phrase, versions[chosen - 1][0], chosen)))
        return recorded, done

    def test_chooses_the_best_version_in_phrase_order(self):
        recorded, done = self.narrate_simulated({"a": [0.9, 1.0], "b": [1.0, 0.5]})
        self.assertEqual(done, [("a", True, 2), ("b", True, 1)])
        self.assertEqual(len(recorded), 4)

    def test_tries_more_only_when_nothing_passes(self):
        recorded, done = self.narrate_simulated({"a": [0.1, 0.2, 0.95, 1.0], "b": [0.1, 0.3, 0.2, 0.1]})
        self.assertEqual(done, [("a", True, 3), ("b", False, 2)])
        self.assertEqual(len([g for g in recorded if g[0] == "a"]), 3)
        self.assertEqual(len([g for g in recorded if g[0] == "b"]), 4)

    def test_quick_mode_stops_at_the_first_approved(self):
        recorded, done = self.narrate_simulated({"a": [0.95], "b": [0.1, 0.92]}, minimum=1)
        self.assertEqual(done, [("a", True, 1), ("b", True, 2)])
        self.assertEqual(len(recorded), 3)

    def test_records_at_the_same_time_up_to_the_limit(self):
        for recorders in (1, 3):
            running, most, order = [], [], []

            def record(phrase, attempt):
                running.append(attempt)
                most.append(len(running))
                time.sleep(0.01)
                running.pop()
                return phrase

            narrate_phrases(list("abcd"), record, lambda phrase, file: (0, []), 3, 6,
                            lambda phrase, versions, chosen: order.append(phrase), recorders)
            self.assertEqual((max(most), order), (recorders, list("abcd")))

    def test_recording_failure_does_not_hang(self):
        def fail(phrase, attempt):
            raise ConnectionResetError

        with self.assertRaises(OSError):
            narrate_phrases(["a"], fail, None, 2, 4, None)

    def test_pace_changes_the_speed(self):
        self.assertEqual(compute_speed("Oi.", "normal"), 1.0)
        self.assertLess(compute_speed("Oi.", "slow"), 0.9)
        self.assertGreater(compute_speed("Oi.", "fast"), 1.1)
        self.assertLess(compute_speed("Oi?", "normal"), 1.0)

    def test_request_carries_the_voice_sample(self):
        with tempfile.TemporaryDirectory() as folder:
            sample = Path(folder) / "voice.wav"
            sample.write_bytes(b"RIFF-test")
            request = request_with_sample("Olá", sample, SAMPLE_TEXT["es"], "pt", 1)
        self.assertEqual(request.full_url, "http://127.0.0.1:3900/generate")
        self.assertIn(b"RIFF-test", request.data)
        self.assertIn(SAMPLE_TEXT["es"].encode(), request.data)

    def test_other_languages_have_a_sample_text(self):
        self.assertEqual(set(SAMPLE_TEXT), {"en", "es", "fr", "it"})

    def test_trims_the_silence(self):
        samples = array.array("h", [0] * 100 + [9000] * 10 + [0] * 100)
        self.assertEqual(len(trim(samples, 100, padding=0.05)), 19)

    def test_evens_out_the_volume_without_distortion(self):
        quiet_part = level(array.array("h", [1000, -1000] * 50))
        loud_part = level(array.array("h", [9000, -9000] * 50))
        self.assertEqual(max(quiet_part), max(loud_part))
        with_peak = level(array.array("h", [600] * 1000 + [30000]))
        self.assertLessEqual(max(with_peak), 32000)

    def test_joins_with_a_pause(self):
        with tempfile.TemporaryDirectory() as folder:
            clip = Path(folder) / "a.wav"
            with wave.open(str(clip), "wb") as audio:
                audio.setparams((1, 2, 1000, 0, "NONE", ""))
                audio.writeframes(array.array("h", [9000] * 1000).tobytes())
            destination = Path(folder) / "b.wav"
            join_clips([clip, clip], destination, pause=0.5)
            with wave.open(str(destination)) as audio:
                self.assertEqual(audio.getnframes(), 2500)


if __name__ == "__main__":
    unittest.main()
