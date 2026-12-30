import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check import NUMBERS, evaluate, syllables, sound

TEXT = "O rato roeu a roupa."


def heard(text, word_seconds=0.3, pause_after=None, pause=0.0, confidence=0.9):
    words, t = [], 0.0
    for i, p in enumerate(text.split()):
        words.append((p, t, t + word_seconds, confidence))
        t += word_seconds + (pause if i == pause_after else 0)
    return words


class CheckTest(unittest.TestCase):
    def problems(self, **kwargs):
        text = kwargs.pop("text", TEXT)
        return " ".join(evaluate(TEXT, heard(text, **kwargs))[1])

    def test_good_narration(self):
        self.assertEqual(evaluate(TEXT, heard(TEXT))[1], [])

    def test_wrong_pronunciation(self):
        self.assertIn("pronunciation", self.problems(text="O gato comeu a sopa."))

    def test_stutter(self):
        self.assertIn("stutter", self.problems(pause_after=1, pause=0.8))

    def test_dragging_and_rushed(self):
        self.assertIn("dragging", self.problems(word_seconds=0.8))
        self.assertIn("rushed", self.problems(word_seconds=0.08))

    def test_unclear_word(self):
        self.assertIn("unclear", self.problems(confidence=0.1))

    def test_understood_dictionary_word_is_not_a_defect(self):
        heard_words = [(p, i, c, 0.1 if "skill" in p else f) for p, i, c, f in heard("Conheça a skill.")]
        self.assertIn("unclear", str(evaluate("Conheça a skill.", heard_words)[1]))
        self.assertEqual(evaluate("Conheça a skill.", heard_words, "Conheça a isquíl.")[1], [])

    def test_hard_word_must_be_recognized(self):
        phrase = "O filme tem um easter egg escondido no final da história."
        wrong = heard(phrase.replace("easter", "yester"))
        self.assertEqual(evaluate(phrase, wrong)[1], [])
        self.assertIn("easter egg", str(evaluate(phrase, wrong, hard=["easter egg"])[1]))
        self.assertEqual(evaluate(phrase, heard(phrase), hard=["easter egg"])[1], [])

    def test_question_that_sounds_like_a_statement(self):
        self.assertIn("question", str(evaluate("Quer mais?", heard("Quer mais."))[1]))
        self.assertEqual(evaluate("Quer mais?", heard("Quer mais?"))[1], [])
        self.assertEqual(evaluate("Quer mais.", heard("Quer mais?"))[1], [])

    def test_silence(self):
        self.assertEqual(evaluate(TEXT, [])[0], -100.0)

    def test_digits_match_spelled_out_numbers(self):
        self.assertEqual(sound("de 3 a 5, ou 42"), sound("de três a cinco, ou quarenta e dois"))

    def test_numbers_in_other_languages(self):
        self.assertEqual(sound("from 3 to 5", "en"), sound("from three to five", "en"))
        self.assertEqual(sound("de 3 à 5", "fr"), sound("de trois à cinq", "fr"))
        for language, names in NUMBERS.items():
            self.assertEqual(len(names.split()), 21, language)

    def test_syllables_with_accents_from_other_languages(self):
        self.assertEqual(syllables("perché"), 2)
        self.assertEqual(syllables("très"), 1)

    def test_digits_count_as_syllables(self):
        self.assertEqual(syllables("de 3 a 5"), syllables("de três a cinco"))
        self.assertEqual(syllables("2026"), 8)

    def test_spellings_that_sound_the_same(self):
        self.assertEqual(sound("Pássaro, é!"), sound("pasaro e"))


if __name__ == "__main__":
    unittest.main()
