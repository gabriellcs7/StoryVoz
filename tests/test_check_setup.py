import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_setup


class VerificarTest(unittest.TestCase):
    def test_todo_uso_tem_itens_conhecidos(self):
        for _, itens in check_setup.USOS.values():
            self.assertLessEqual(set(itens), set(check_setup.ITENS))

    def test_relatorio_diz_o_que_falta(self):
        linhas, tudo = check_setup.montar_relatorio(
            ["captions"], {"ffmpeg": (False, "install it with: x")})
        self.assertFalse(tudo)
        self.assertIn("MISSING  Captions synced with the audio: ffmpeg", linhas)
        self.assertIn("[ ] ffmpeg: install it with: x", linhas)
        self.assertTrue(check_setup.montar_relatorio(["captions"], {"ffmpeg": (True, "ok")})[1])

    def test_programa_fechado_nao_aparece_como_falta(self):
        resultados = {"ffmpeg": (True, "ok"), "Transcriber (faster-whisper)": (True, "ok"),
                      "Voice Studio": (False, check_setup.FECHADO)}
        linhas, tudo = check_setup.montar_relatorio(["voicestudio"], resultados)
        self.assertFalse(tudo)
        self.assertTrue(linhas[0].startswith("OPEN"))
        resultados["ffmpeg"] = (False, "instale")
        self.assertTrue(check_setup.montar_relatorio(["voicestudio"], resultados)[0][0]
                        .startswith("MISSING"))

    def test_nunca_mostra_a_chave(self):
        with mock.patch.dict(os.environ, {"ELEVENLABS_API_KEY": "segredo-123"}):
            pronto, detalhe = check_setup.ver_chave("ELEVENLABS_API_KEY", "x")
        self.assertTrue(pronto)
        self.assertNotIn("segredo", detalhe)

    def test_diferencia_fechado_de_nao_instalado(self):
        with mock.patch("check_setup.voicestudio.esta_aberto", return_value=False):
            with mock.patch("check_setup.pasta_do_voice_studio", return_value=Path(".")):
                self.assertIn("closed", check_setup.ver_voice_studio()[1])
            with mock.patch("check_setup.pasta_do_voice_studio", return_value=None), \
                    mock.patch("check_setup.shutil.disk_usage", return_value=mock.Mock(free=3e9)):
                aviso = check_setup.ver_voice_studio()[1]
        self.assertIn("5 to 10 GB", aviso)
        self.assertIn("free up space", aviso)


if __name__ == "__main__":
    unittest.main()
