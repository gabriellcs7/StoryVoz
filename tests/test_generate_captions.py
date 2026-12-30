import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from generate_captions import dividir, formatar_tempo, gerar_srt


class LegendasTest(unittest.TestCase):
    def test_nao_junta_frases(self):
        self.assertEqual(dividir("Um dois. Três quatro cinco!", 2),
                         ["Um dois.", "Três quatro", "cinco!"])

    def test_nao_deixa_palavra_sozinha(self):
        self.assertEqual(dividir("a b c d e f g", 6), ["a b c d", "e f g"])

    def test_formato_do_tempo(self):
        self.assertEqual(formatar_tempo(3661.5), "01:01:01,500")

    def test_ultima_legenda_termina_na_duracao(self):
        srt = gerar_srt("um dois três quatro", 8, 2)
        self.assertIn("00:00:00,000 --> 00:00:04,000", srt)
        self.assertIn("00:00:04,000 --> 00:00:08,000", srt)


if __name__ == "__main__":
    unittest.main()
