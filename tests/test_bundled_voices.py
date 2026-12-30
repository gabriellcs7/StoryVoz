import sys
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from bundled_voices import PRIMEIRA, amostra, carregar


class VozesProntasTest(unittest.TestCase):
    def test_ha_duas_vozes_femininas_e_duas_masculinas(self):
        vozes = carregar()
        self.assertIn(PRIMEIRA, vozes)
        self.assertEqual(sorted(v["gender"] for v in vozes.values()),
                         ["female", "female", "male", "male"])

    def test_cada_voz_tem_audio_e_texto(self):
        for nome in carregar():
            with self.subTest(nome):
                arquivo, texto = amostra(nome)
                self.assertTrue(texto)
                with wave.open(str(arquivo)) as audio:
                    self.assertEqual((audio.getnchannels(), audio.getsampwidth()), (1, 2))
                    self.assertLess(audio.getnframes() / audio.getframerate(), 20)


if __name__ == "__main__":
    unittest.main()
