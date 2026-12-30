import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from hard_words import find


class HardWordsTest(unittest.TestCase):
    def test_joins_foreign_words_into_one_expression(self):
        self.assertEqual(find("O filme tem um easter egg no final."), [("easter egg", "foreign")])

    def test_ignores_native_words(self):
        native = {
            "pt": "Vem tomar um café com a gente? Preencher, cooperar, voo, veem, ao redor da água.",
            "es": "El reloj es perenne. Leer y cooperar con la ciudad, ¡qué calle tan feliz!",
            "fr": "Une idée créée pour coopérer avec les gens, dans la maison.",
            "it": "Le idee del bar non sono per il cane, ed è un sistema di città.",
            "en": "Fresh carrot cake, every afternoon. Will you have a coffee with us?",
        }
        for language, text in native.items():
            with self.subTest(language):
                self.assertEqual(find(text, language), [])

    def test_finds_foreign_words_in_every_language(self):
        for language in ("pt", "es", "fr", "it"):
            with self.subTest(language):
                self.assertEqual(find("software", language), [("software", "foreign")])
        self.assertEqual(find("a piñata", "en"), [("piñata", "foreign")])

    def test_finds_acronyms_links_and_tags(self):
        self.assertEqual(find("A ONG e a I.A. em www.exemplo.com e @perfil."),
                         [("ONG", "acronym"), ("I.A.", "acronym"),
                          ("www.exemplo.com", "link or tag"), ("@perfil", "link or tag")])

    def test_text_in_capitals_is_not_an_acronym(self):
        self.assertEqual(find("BOLO DE CENOURA"), [])

    def test_skips_what_was_already_taught(self):
        self.assertEqual(find("Um easter egg.", "pt", {"Easter Egg": "íster ég"}), [])
        self.assertEqual(find("Uma skill e um software.", "pt", {"skill": "isquíl"}),
                         [("software", "foreign")])

    def test_does_not_repeat(self):
        self.assertEqual(find("software\nsoftware"), [("software", "foreign")])


if __name__ == "__main__":
    unittest.main()
