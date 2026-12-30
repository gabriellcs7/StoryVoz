import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pronunciation import aplicar, carregar, salvar, para_libra


class PronunciaTest(unittest.TestCase):
    def test_troca_so_palavras_inteiras(self):
        self.assertEqual(aplicar("IA na praia, ia.", {"IA": "i á"}), "i á na praia, i á.")

    def test_expressao_maior_vale_primeiro(self):
        dicionario = {"Voz": "vóz", "Story Voz": "Estóri Vóz"}
        self.assertEqual(aplicar("story voz", dicionario), "Estóri Vóz")

    def test_nao_troca_o_que_ja_trocou(self):
        self.assertEqual(aplicar("a b", {"a": "b", "b": "c"}), "b c")

    def test_corrige_skill_so_na_libra_em_portugues(self):
        self.assertEqual(aplicar("Conheça a Skill.", para_libra({}, "pt")), "Conheça a isquíl.")
        self.assertEqual(aplicar("três skills", para_libra({}, "pt")), "três isquíls")
        self.assertEqual(para_libra({}, "en"), {})
        # O que a pessoa ensinou vale mais que a correção pronta.
        self.assertEqual(aplicar("skill", para_libra({"Skill": "squiu"}, "pt")), "squiu")

    def test_salva_e_carrega(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "nova" / "p.json"
            self.assertEqual(carregar(caminho), {})
            salvar({"IA": "i á"}, caminho)
            self.assertEqual(carregar(caminho), {"IA": "i á"})


if __name__ == "__main__":
    unittest.main()
