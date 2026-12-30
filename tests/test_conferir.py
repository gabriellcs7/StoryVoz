import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from conferir import NUMEROS, avaliar, silabas, som

TEXTO = "O rato roeu a roupa."


def ouvido(texto, passo=0.3, pausa_apos=None, pausa=0.0, confianca=0.9):
    palavras, t = [], 0.0
    for i, p in enumerate(texto.split()):
        palavras.append((p, t, t + passo, confianca))
        t += passo + (pausa if i == pausa_apos else 0)
    return palavras


class ConferirTest(unittest.TestCase):
    def problemas(self, **kwargs):
        texto = kwargs.pop("texto", TEXTO)
        return " ".join(avaliar(TEXTO, ouvido(texto, **kwargs))[1])

    def test_narracao_boa(self):
        self.assertEqual(avaliar(TEXTO, ouvido(TEXTO))[1], [])

    def test_pronuncia_errada(self):
        self.assertIn("pronúncia", self.problemas(texto="O gato comeu a sopa."))

    def test_travamento(self):
        self.assertIn("travamento", self.problemas(pausa_apos=1, pausa=0.8))

    def test_arrastada_e_atropelada(self):
        self.assertIn("arrastada", self.problemas(passo=0.8))
        self.assertIn("atropelada", self.problemas(passo=0.08))

    def test_palavra_pouco_clara(self):
        self.assertIn("pouco clara", self.problemas(confianca=0.1))

    def test_palavra_do_dicionario_entendida_nao_e_defeito(self):
        ouvidas = [(p, i, c, 0.1 if "skill" in p else f) for p, i, c, f in ouvido("Conheça a skill.")]
        self.assertIn("pouco clara", str(avaliar("Conheça a skill.", ouvidas)[1]))
        self.assertEqual(avaliar("Conheça a skill.", ouvidas, "Conheça a isquíl.")[1], [])

    def test_pergunta_que_soa_como_afirmacao(self):
        self.assertIn("pergunta", str(avaliar("Quer mais?", ouvido("Quer mais."))[1]))
        self.assertEqual(avaliar("Quer mais?", ouvido("Quer mais?"))[1], [])
        self.assertEqual(avaliar("Quer mais.", ouvido("Quer mais?"))[1], [])

    def test_silencio(self):
        self.assertEqual(avaliar(TEXTO, [])[0], -100.0)

    def test_numero_em_algarismo_vale_por_extenso(self):
        self.assertEqual(som("de 3 a 5, ou 42"), som("de três a cinco, ou quarenta e dois"))

    def test_numeros_nos_outros_idiomas(self):
        self.assertEqual(som("from 3 to 5", "en"), som("from three to five", "en"))
        self.assertEqual(som("de 3 à 5", "fr"), som("de trois à cinq", "fr"))
        for idioma, nomes in NUMEROS.items():
            self.assertEqual(len(nomes.split()), 21, idioma)

    def test_silabas_com_acentos_de_outros_idiomas(self):
        self.assertEqual(silabas("perché"), 2)
        self.assertEqual(silabas("très"), 1)

    def test_algarismos_contam_como_silabas(self):
        self.assertEqual(silabas("de 3 a 5"), silabas("de três a cinco"))
        self.assertEqual(silabas("2026"), 8)

    def test_grafias_que_soam_igual(self):
        self.assertEqual(som("Pássaro, é!"), som("pasaro e"))


if __name__ == "__main__":
    unittest.main()
