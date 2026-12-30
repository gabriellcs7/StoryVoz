import base64
import io
import json
import math
import os
import shutil
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gemini
import generate_audio


class GeminiTest(unittest.TestCase):
    def test_pedido(self):
        pedido = gemini.montar_pedido("Oi.", "Puck", "segredo", "lite", "cheerful")
        corpo = json.loads(pedido.data)
        self.assertEqual(corpo["model"], "gemini-3.8-flash-lite-tts")
        self.assertEqual(corpo["generation_config"]["speech_config"], [{"voice": "Puck"}])
        fala = corpo["input"][0]["content"][0]
        self.assertEqual((fala["text"], fala["annotations"][0]["style"]), ("Oi.", "cheerful"))
        # A chave vai no cabeçalho: no endereço, ela poderia aparecer em registros.
        self.assertNotIn("segredo", pedido.full_url + pedido.data.decode())

    def test_sem_estilo_nao_manda_instrucao(self):
        corpo = json.loads(gemini.montar_pedido("Oi.", "Kore", "x").data)
        self.assertNotIn("annotations", corpo["input"][0]["content"][0])

    def test_extrai_o_audio(self):
        resposta = {"steps": [{"type": "user_input"}, {"type": "model_output", "content": [
            {"type": "audio", "data": base64.b64encode(b"RIFF").decode()}]}]}
        self.assertEqual(gemini.extrair_audio(json.dumps(resposta)), b"RIFF")
        with self.assertRaisesRegex(ValueError, "sem áudio"):
            gemini.extrair_audio('{"steps": []}')

    @unittest.skipUnless(shutil.which("ffmpeg"), "precisa do ffmpeg")
    def test_gera_do_pedido_ao_mp3(self):
        som = io.BytesIO()
        with wave.open(som, "wb") as arquivo:
            arquivo.setparams((1, 2, 24000, 0, "NONE", ""))
            arquivo.writeframes(b"".join(struct.pack("<h", int(6000 * math.sin(n / 9)))
                                         for n in range(48000)))
        resposta = json.dumps({"steps": [{"content": [
            {"type": "audio", "data": base64.b64encode(som.getvalue()).decode()}]}]})
        with tempfile.TemporaryDirectory() as pasta:
            roteiro, saida = Path(pasta, "r.txt"), Path(pasta, "n.mp3")
            roteiro.write_text("Olá.", encoding="utf-8")
            argumentos = ["x", str(roteiro), "--ferramenta", "gemini", "--voz", "Puck",
                          "--saida", str(saida), "--sem-dicionario"]
            with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "x"}), \
                    mock.patch.object(sys, "stdout"), mock.patch.object(sys, "stderr"), \
                    mock.patch("generate_audio.baixar", return_value=resposta) as baixar:
                with mock.patch.object(sys, "argv", argumentos):
                    with self.assertRaisesRegex(SystemExit, "vai para o Google"):
                        generate_audio.main()
                baixar.assert_not_called()
                with mock.patch.object(sys, "argv", argumentos + ["--confirmar"]):
                    generate_audio.main()
            self.assertGreater(saida.stat().st_size, 1000)
            self.assertEqual(len(list(Path(pasta).iterdir())), 2)

    def test_explica_o_limite_gratuito(self):
        self.assertIn("lite", gemini.explicar_erro(429))
        self.assertIn("chave", gemini.explicar_erro(403))


if __name__ == "__main__":
    unittest.main()
