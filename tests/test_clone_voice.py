import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from clone_voice import problema_na_gravacao
from voicestudio import montar_formulario


class ClonarTest(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = Path(pasta.name)

    def gravacao(self, segundos):
        caminho = self.pasta / "voz.wav"
        with wave.open(str(caminho), "wb") as audio:
            audio.setparams((1, 2, 8000, 0, "NONE", ""))
            audio.writeframes(b"\0\0" * 8000 * segundos)
        return caminho

    def test_aceita_duracao_boa(self):
        self.assertIsNone(problema_na_gravacao(self.gravacao(15)))

    def test_recusa_curta_longa_e_inexistente(self):
        self.assertIn("10 to 20", problema_na_gravacao(self.gravacao(2)))
        self.assertIn("10 to 20", problema_na_gravacao(self.gravacao(30)))
        self.assertIsNotNone(problema_na_gravacao(self.pasta / "nada.wav"))

    def test_mede_m4a_com_o_ffprobe(self):
        caminho = self.pasta / "voz.m4a"
        caminho.write_bytes(b"x")
        resposta = subprocess.CompletedProcess([], 0, stdout="45.2\n")
        with mock.patch("clone_voice.subprocess.run", return_value=resposta):
            self.assertIn("45s", problema_na_gravacao(caminho))
        with mock.patch("clone_voice.subprocess.run", side_effect=FileNotFoundError):
            self.assertIsNone(problema_na_gravacao(caminho))

    def test_formulario_leva_campos_e_audio(self):
        corpo, cabecalhos = montar_formulario({"name": "My Voice"}, self.gravacao(10))
        self.assertIn(b"My Voice", corpo)
        self.assertIn(b'name="ref_audio"', corpo)
        self.assertIn("boundary=", cabecalhos["Content-Type"])


if __name__ == "__main__":
    unittest.main()
