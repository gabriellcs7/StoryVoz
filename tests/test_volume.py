import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from volume import ajustar, ler_medidas, montar_filtro

SAIDA = """[Parsed_loudnorm_0 @ 000]
{
    "input_i" : "-23.10",
    "input_tp" : "-4.20",
    "input_lra" : "3.00",
    "input_thresh" : "-33.20",
    "target_offset" : "0.10"
}
"""


class VolumeTest(unittest.TestCase):
    def test_le_o_volume_medido(self):
        self.assertEqual(ler_medidas(SAIDA), -23.1)

    def test_audio_mudo_ou_saida_estranha(self):
        with self.assertRaisesRegex(ValueError, "silent"):
            ler_medidas(SAIDA.replace("-23.10", "-inf"))
        with self.assertRaises(ValueError):
            ler_medidas("nada")

    def test_compensa_o_que_o_limite_de_picos_tirou(self):
        with mock.patch("volume.medir", side_effect=[-22, -15, -14.1]), \
                mock.patch("volume.subprocess.run") as ffmpeg:
            self.assertEqual(ajustar("a.wav", "b.mp3"), (-22, -14.1))
        self.assertIn(montar_filtro(9), ffmpeg.call_args.args[0])

    def test_nao_reforca_demais(self):
        with mock.patch("volume.medir", side_effect=[-22, -20, -18, -18]), \
                mock.patch("volume.subprocess.run") as ffmpeg:
            ajustar("a.wav", "b.mp3")
        self.assertIn(montar_filtro(11), ffmpeg.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
