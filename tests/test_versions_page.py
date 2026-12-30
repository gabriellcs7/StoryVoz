import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from versions_page import montar_pagina

DADOS = {"frases": {
    "10": {"frase": "Última.", "falada": "Última.", "escolhida": 1,
           "versoes": [{"arquivo": "10-1.wav", "problemas": []}]},
    "2": {"frase": "<b>Oi</b>", "falada": "Oi", "escolhida": 2,
          "versoes": [{"arquivo": "02-1.wav", "problemas": ["fala arrastada"]},
                      {"arquivo": "02-2.wav", "problemas": []}]},
}}


class PaginaVersoesTest(unittest.TestCase):
    def setUp(self):
        self.pagina = montar_pagina(DADOS, 'meu "vídeo"', lambda nome: f"som/{nome}")

    def test_marca_a_versao_em_uso(self):
        self.assertIn('name="f2" value="2" checked', self.pagina)
        self.assertNotIn('name="f2" value="1" checked', self.pagina)

    def test_segue_a_ordem_do_roteiro(self):
        self.assertLess(self.pagina.index("som/02-1.wav"), self.pagina.index("10-1.wav"))

    def test_mostra_avisos_e_escapa_o_texto(self):
        self.assertIn("Atenção: fala arrastada", self.pagina)
        self.assertIn("&lt;b&gt;Oi", self.pagina)
        self.assertIn("meu &quot;vídeo&quot;", self.pagina)


if __name__ == "__main__":
    unittest.main()
