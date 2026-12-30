import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from sync import ler_pausas, tempos, trechos_de_fala


class SincronizarTest(unittest.TestCase):
    def test_le_a_saida_do_ffmpeg(self):
        saida = ("  Duration: 00:00:10.00, start: 0\n"
                 "silence_start: 0\nsilence_end: 0.5 | silence_duration: 0.5\n"
                 "silence_start: 9\n")
        self.assertEqual(ler_pausas(saida), (10.0, [(0.0, 0.5), (9.0, 10.0)]))

    def test_tira_os_silencios(self):
        self.assertEqual(trechos_de_fala(10, [(0, 1), (4, 5), (9, 10)]), [(1, 4), (5, 9)])

    def test_frase_termina_na_pausa(self):
        resultado = tempos(["Uma frase.", "Outra frase maior aqui."], 10, [(4, 5)])
        self.assertEqual([tuple(round(x, 2) for x in par) for par in resultado],
                         [(0.0, 4.0), (5.0, 10.0)])

    def test_sem_pausas_divide_o_tempo(self):
        resultado = tempos(["abcd", "abcd"], 8, [])
        self.assertEqual(resultado, [(0.0, 4.0), (4.0, 8.0)])

    def test_audio_mudo(self):
        self.assertEqual(tempos(["a"], 5, [(0, 5)]), [])


if __name__ == "__main__":
    unittest.main()
