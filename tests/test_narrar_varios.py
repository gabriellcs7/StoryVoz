import argparse
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import narrar_varios
from frases_guardadas import INDICE


class NarrarVariosTest(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.pasta = Path(temporaria.name)

    def criar(self, nome, texto="Olá."):
        caminho = self.pasta / nome
        caminho.parent.mkdir(exist_ok=True)
        caminho.write_text(texto, encoding="utf-8")
        return caminho

    def test_lista_a_pasta_em_ordem(self):
        for nome in ("2-fim.txt", "1-inicio.txt", "foto.png"):
            self.criar(nome)
        nomes = [r.name for r in narrar_varios.listar_roteiros([self.pasta])]
        self.assertEqual(nomes, ["1-inicio.txt", "2-fim.txt"])

    def test_recusa_nomes_repetidos_e_pasta_vazia(self):
        with self.assertRaisesRegex(ValueError, "nenhum"):
            narrar_varios.listar_roteiros([self.pasta])
        with self.assertRaisesRegex(ValueError, "mesmo nome"):
            narrar_varios.listar_roteiros([self.criar("a/x.txt"), self.criar("b/x.txt")])

    def test_guarda_o_que_ficou_pela_metade(self):
        saida = self.pasta / "x.mp3"
        self.assertIsNone(narrar_varios.separar_parcial(saida))
        self.criar(f"x-parcial/{INDICE}", "velha")
        self.criar(f"x-frases/{INDICE}", "nova")
        parcial = narrar_varios.separar_parcial(saida)
        self.assertEqual((parcial / INDICE).read_text(), "nova")
        self.assertFalse((self.pasta / "x-frases").exists())

    def test_ao_continuar_nao_manda_a_voz_de_novo(self):
        args = argparse.Namespace(voz="Minha Voz", tentativas=3, padrao=None, libra=None, confirmar=True, idioma="en", ritmo=None,
                                  amostra=None, texto_amostra=None, rapido=True)
        comando = narrar_varios.montar_comando("r.txt", "r.mp3", args, None)
        self.assertEqual(comando[-6:], ["--voz", "Minha Voz", "--tentativas", "3", "--idioma", "en"])
        comando = narrar_varios.montar_comando("r.txt", "r.mp3", args, "r-parcial")
        self.assertNotIn("--voz", comando)
        self.assertEqual(comando[-3:], ["--rapido", "--aproveitar", "r-parcial"])

    def test_libra_dispensa_a_confirmacao(self):
        args = argparse.Namespace(voz="default", tentativas=3, padrao=None, libra="omar",
                                  confirmar=False, idioma=None, ritmo=None, amostra=None,
                                  texto_amostra=None, rapido=False)
        comando = narrar_varios.montar_comando("r.txt", "r.mp3", args, None)
        self.assertNotIn("--confirmar", comando)
        self.assertEqual(comando[-2:], ["--libra", "omar"])

    def rodar(self, resultado):
        """Roda a fila com o gravador simulado; `resultado` recebe o comando."""
        argumentos = ["narrar_varios.py", str(self.pasta), "--pasta", str(self.pasta / "sai"),
                      "--confirmar"]
        with mock.patch.object(sys, "argv", argumentos), \
                mock.patch.object(sys, "stdout"), mock.patch.object(sys, "stderr"), \
                mock.patch("narrar_varios.voicestudio.esta_aberto", return_value=True), \
                mock.patch("narrar_varios.subprocess.run", side_effect=resultado) as gravador:
            try:
                narrar_varios.main()
            except SystemExit as fim:
                return gravador.call_count, fim.code
        return gravador.call_count, None

    def test_uma_falha_nao_para_a_fila_e_so_ela_e_refeita(self):
        for nome in ("a.txt", "b.txt", "c.txt"):
            self.criar(nome)

        def gravar(comando, falhar="b"):
            saida = Path(comando[comando.index("--saida") + 1])
            if saida.stem != falhar:
                saida.write_bytes(b"som")
            return mock.Mock(returncode=0)

        chamadas, fim = self.rodar(gravar)
        self.assertEqual(chamadas, 3)
        self.assertIn("só o que falta", fim)
        self.assertEqual(self.rodar(lambda comando: gravar(comando, None)), (1, None))


if __name__ == "__main__":
    unittest.main()
