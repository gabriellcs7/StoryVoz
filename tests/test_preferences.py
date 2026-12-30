import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from preferences import carregar, interpretar, salvar


class PreferenciasTest(unittest.TestCase):
    def test_guarda_e_le(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "nova" / "preferencias.json"
            self.assertEqual(carregar(caminho), {})
            salvar({"voz": "Locução"}, caminho)
            self.assertEqual(carregar(caminho), {"voz": "Locução"})

    def test_interpreta_campo_e_valor(self):
        self.assertEqual(interpretar("voz=Minha Voz"), ("voz", "Minha Voz"))
        self.assertEqual(interpretar("comercial=Nao"), ("comercial", "não"))
        self.assertEqual(interpretar("ritmo=Rápido"), ("ritmo", "rapido"))

    def test_recusa_o_que_nao_serve(self):
        for item in ("senha=123", "voz", "voz=", "idioma=alemão", "duracao=curta", "duracao=0"):
            with self.subTest(item), self.assertRaises(ValueError):
                interpretar(item)


if __name__ == "__main__":
    unittest.main()
