import array
import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from narrar_conferido import TEXTO_AMOSTRA, aparar, calcular_velocidade, dividir_frases, juntar, narrar_frases, nivelar, pedido_com_amostra


class NarrarTest(unittest.TestCase):
    def test_pergunta_vai_com_a_resposta(self):
        self.assertEqual(dividir_frases("Quer testar? Comente voz. Até logo."),
                         ["Quer testar? Comente voz.", "Até logo."])

    def test_pontuacao_do_espanhol(self):
        self.assertEqual(dividir_frases("Hola a todos. ¿Quieres probar? Comenta."),
                         ["Hola a todos.", "¿Quieres probar? Comenta."])

    def test_nao_corta_sigla(self):
        self.assertEqual(dividir_frases("Qual voz de I.A. eu uso?"),
                         ["Qual voz de I.A. eu uso?"])

    def narrar(self, notas, minimo=2):
        """Simula a narração: `notas` traz, por frase, a nota de cada versão."""
        gravadas, prontas = [], []

        def gravar(frase, vez):
            gravadas.append((frase, vez))
            return (frase, vez)

        def avaliar(frase, arquivo):
            nota = notas[frase][arquivo[1] - 1]
            return nota, [] if nota >= 0.9 else ["defeito"]

        narrar_frases(list(notas), gravar, avaliar, minimo, 4,
                      lambda frase, versoes, escolhida: prontas.append(
                          (frase, versoes[escolhida - 1][0], escolhida)))
        return gravadas, prontas

    def test_escolhe_a_melhor_versao_na_ordem_das_frases(self):
        gravadas, prontas = self.narrar({"a": [0.9, 1.0], "b": [1.0, 0.5]})
        self.assertEqual(prontas, [("a", True, 2), ("b", True, 1)])
        self.assertEqual(len(gravadas), 4)

    def test_tenta_mais_vezes_so_quando_nada_passa(self):
        gravadas, prontas = self.narrar({"a": [0.1, 0.2, 0.95, 1.0], "b": [0.1, 0.3, 0.2, 0.1]})
        self.assertEqual(prontas, [("a", True, 3), ("b", False, 2)])
        self.assertEqual(len([g for g in gravadas if g[0] == "a"]), 3)
        self.assertEqual(len([g for g in gravadas if g[0] == "b"]), 4)

    def test_modo_rapido_para_na_primeira_aprovada(self):
        gravadas, prontas = self.narrar({"a": [0.95], "b": [0.1, 0.92]}, minimo=1)
        self.assertEqual(prontas, [("a", True, 1), ("b", True, 2)])
        self.assertEqual(len(gravadas), 3)

    def test_falha_na_gravacao_nao_trava(self):
        def falhar(frase, vez):
            raise ConnectionResetError

        with self.assertRaises(OSError):
            narrar_frases(["a"], falhar, None, 2, 4, None)

    def test_ritmo_muda_a_velocidade(self):
        self.assertEqual(calcular_velocidade("Oi.", "normal"), 1.0)
        self.assertLess(calcular_velocidade("Oi.", "lento"), 0.9)
        self.assertGreater(calcular_velocidade("Oi.", "rapido"), 1.1)
        self.assertLess(calcular_velocidade("Oi?", "normal"), 1.0)

    def test_pedido_leva_a_amostra_da_voz(self):
        with tempfile.TemporaryDirectory() as pasta:
            amostra = Path(pasta) / "voz.wav"
            amostra.write_bytes(b"RIFF-teste")
            pedido = pedido_com_amostra("Olá", amostra, TEXTO_AMOSTRA["es"], "pt", 1)
        self.assertEqual(pedido.full_url, "http://127.0.0.1:3900/generate")
        self.assertIn(b"RIFF-teste", pedido.data)
        self.assertIn(TEXTO_AMOSTRA["es"].encode(), pedido.data)

    def test_ha_texto_de_amostra_nos_outros_idiomas(self):
        self.assertEqual(set(TEXTO_AMOSTRA), {"en", "es", "fr", "it"})

    def test_apara_o_silencio(self):
        amostras = array.array("h", [0] * 100 + [9000] * 10 + [0] * 100)
        self.assertEqual(len(aparar(amostras, 100, folga=0.05)), 19)

    def test_iguala_o_volume_sem_distorcer(self):
        baixa = nivelar(array.array("h", [1000, -1000] * 50))
        alta = nivelar(array.array("h", [9000, -9000] * 50))
        self.assertEqual(max(baixa), max(alta))
        com_pico = nivelar(array.array("h", [600] * 1000 + [30000]))
        self.assertLessEqual(max(com_pico), 32000)

    def test_junta_com_pausa(self):
        with tempfile.TemporaryDirectory() as pasta:
            trecho = Path(pasta) / "a.wav"
            with wave.open(str(trecho), "wb") as audio:
                audio.setparams((1, 2, 1000, 0, "NONE", ""))
                audio.writeframes(array.array("h", [9000] * 1000).tobytes())
            destino = Path(pasta) / "b.wav"
            juntar([trecho, trecho], destino, pausa=0.5)
            with wave.open(str(destino)) as audio:
                self.assertEqual(audio.getnframes(), 2500)


if __name__ == "__main__":
    unittest.main()
