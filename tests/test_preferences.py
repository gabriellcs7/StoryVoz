import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from preferences import carregar, interpretar, salvar


class PreferenciasTest(unittest.TestCase):
    def test_guarda_e_le(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "nova" / "preferences.json"
            self.assertEqual(carregar(caminho), {})
            salvar({"voice": "Locução"}, caminho)
            self.assertEqual(carregar(caminho), {"voice": "Locução"})

    def test_aproveita_o_que_foi_guardado_em_portugues(self):
        with tempfile.TemporaryDirectory() as pasta:
            antigas = {"voz": "feminina-jovem", "ritmo": "rapido", "comercial": "não", "tom": "leve"}
            salvar(antigas, Path(pasta) / "preferencias.json")
            self.assertEqual(carregar(Path(pasta) / "preferences.json"), {
                "voice": "young-female", "pace": "fast", "commercial": "no", "tone": "leve"})

    def test_interpreta_campo_e_valor(self):
        self.assertEqual(interpretar("voice=Minha Voz"), ("voice", "Minha Voz"))
        self.assertEqual(interpretar("commercial=No"), ("commercial", "no"))
        self.assertEqual(interpretar("pace=Fast"), ("pace", "fast"))

    def test_recusa_o_que_nao_serve(self):
        for item in ("password=123", "voice", "voice=", "language=german", "duration=short", "duration=0"):
            with self.subTest(item), self.assertRaises(ValueError):
                interpretar(item)


if __name__ == "__main__":
    unittest.main()
