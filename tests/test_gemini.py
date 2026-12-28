import base64
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import gemini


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

    def test_explica_o_limite_gratuito(self):
        self.assertIn("lite", gemini.explicar_erro(429))
        self.assertIn("chave", gemini.explicar_erro(403))


if __name__ == "__main__":
    unittest.main()
