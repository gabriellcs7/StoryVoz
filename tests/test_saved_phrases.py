import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from saved_phrases import Guardadas, abrir, escolher, pasta_de, separar


class FrasesGuardadasTest(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.pasta = Path(temporaria.name)

    def test_guarda_e_abre_pelo_nome_da_narracao(self):
        trecho = self.pasta / "x.wav"
        trecho.write_bytes(b"som")
        narracao = self.pasta / "video.mp3"
        novas = Guardadas(pasta_de(narracao), "default", "female", "pt", (trecho, "Oi."))
        for numero in (10, 2):
            novas.guardar(numero, "Oi", f"fala {numero}", [(trecho, []), (trecho, ["x"])], 2, 3)
        pasta, dados = abrir(narracao)
        self.assertEqual(pasta.name, "video-phrases")
        self.assertEqual(dados["texto_amostra"], "Oi.")
        self.assertEqual((pasta / dados["amostra"]).read_bytes(), b"som")
        self.assertEqual([a.name for a in novas.arquivos()], ["02-2.wav", "10-2.wav"])

    def test_abre_narracoes_do_formato_antigo(self):
        antiga = {"ritmo": "rapido", "frases": {"1": {"falada": "a", "arquivo": "01.wav", "semente": 6,
                                   "problemas": ["x"]}}}
        pasta = self.pasta / "video-frases"
        pasta.mkdir()
        (pasta / "narracao.json").write_text(json.dumps(antiga), encoding="utf-8")
        encontrada, dados = abrir(self.pasta / "video.mp3")
        self.assertEqual((encontrada, dados["ritmo"]), (pasta, "fast"))
        frase = dados["frases"]["1"]
        self.assertEqual(frase["versoes"], [{"arquivo": "01.wav", "problemas": ["x"]}])
        self.assertEqual(frase["escolhida"], 1)

    def test_escolhe_outra_versao(self):
        frases = {"2": {"versoes": [{}, {}, {}], "escolhida": 1}}
        escolher(frases, ["2:3"])
        self.assertEqual(frases["2"]["escolhida"], 3)
        for errada in ("2:4", "2:0", "2", "5:1", "abc"):
            with self.subTest(errada), self.assertRaises(ValueError):
                escolher(frases, [errada])

    def separar(self, falas, refazer=()):
        guardadas = {"1": {"falada": "a", "semente": 2}, "2": {"falada": "b", "semente": 5}}
        prontos, pendentes = separar([(n, f, f) for n, f in enumerate(falas, 1)],
                                     guardadas, refazer)
        return [i[0] for i, _ in prontos], [(i[0], semente) for i, semente in pendentes]

    def test_refaz_so_a_frase_pedida_com_outra_semente(self):
        self.assertEqual(self.separar("ab", [2]), ([1], [(2, 5)]))

    def test_grava_so_o_que_mudou_no_roteiro(self):
        self.assertEqual(self.separar("axb"), ([1, 3], [(2, 0)]))


if __name__ == "__main__":
    unittest.main()
