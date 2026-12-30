import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from generate_audio import montar_pedido, nomes_de_saida, sementes


class AudioTest(unittest.TestCase):
    def test_elevenlabs_envia_chave_e_modelo(self):
        pedido = montar_pedido("Olá", "abc", "chave-falsa")
        self.assertTrue(pedido.full_url.startswith("https://api.elevenlabs.io/"))
        self.assertEqual(pedido.get_header("Xi-api-key"), "chave-falsa")
        self.assertEqual(json.loads(pedido.data)["model_id"], "eleven_multilingual_v2")

    def test_voicestudio_fica_no_computador_e_sem_chave(self):
        pedido = montar_pedido("Olá", "default", "chave-falsa", "voicestudio")
        self.assertTrue(pedido.full_url.startswith("http://127.0.0.1:3900/"))
        self.assertIsNone(pedido.get_header("Xi-api-key"))

    def test_voicestudio_informa_idioma_e_qualidade(self):
        corpo = json.loads(montar_pedido("Olá", "default", ferramenta="voicestudio", semente=7).data)
        self.assertEqual((corpo["language"], corpo["num_step"], corpo["seed"]), ("pt", 32, 7))

    def test_voz_padrao_usa_a_configuracao_preferida(self):
        corpo = json.loads(montar_pedido("Olá", "default", ferramenta="voicestudio").data)
        self.assertEqual(corpo["instruct"], "female, young adult, moderate pitch")
        self.assertEqual(corpo["seed"], 2)

    def test_voz_clonada_nao_recebe_descricao(self):
        corpo = json.loads(montar_pedido("Olá", "minha-voz", ferramenta="voicestudio").data)
        self.assertNotIn("instruct", corpo)
        self.assertNotIn("seed", corpo)

    def test_variacoes_comecam_pela_preferida(self):
        self.assertEqual(sementes(3), [2, 1, 3])
        self.assertEqual(nomes_de_saida("n.mp3", 2), ["n-1.mp3", "n-2.mp3"])
        self.assertEqual(nomes_de_saida("n.mp3", 1), ["n.mp3"])

    def test_voz_descrita_substitui_a_preferida(self):
        pedido = montar_pedido("Olá", "default", ferramenta="voicestudio", genero="male",
                               descricao="female, elderly")
        corpo = json.loads(pedido.data)
        self.assertEqual((corpo["instruct"], corpo["language"]), ("female, elderly", "pt"))

    def test_nome_da_voz_nao_altera_o_caminho(self):
        self.assertIn("..%2Fx", montar_pedido("Olá", "../x", "k").full_url)


if __name__ == "__main__":
    unittest.main()
