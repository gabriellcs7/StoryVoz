import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roteiro import decodificar, ler, separar_tempos


class RoteiroTest(unittest.TestCase):
    def test_aceita_as_codificacoes_do_windows(self):
        for codificacao in ("utf-8", "utf-8-sig", "utf-16", "cp1252"):
            with self.subTest(codificacao):
                self.assertEqual(decodificar("narração".encode(codificacao)), "narração")

    def test_separa_os_tempos_das_falas(self):
        self.assertEqual(separar_tempos("[0:00] Oi.\n\n[0:03.5] Tudo bem?\n[1:02:03] Tchau."),
                         ("Oi.\nTudo bem?\nTchau.", [0, 3.5, 3723]))
        # Horário dentro da fala não é marca.
        self.assertEqual(separar_tempos("10:30 da manhã."), ("10:30 da manhã.", None))

    def test_recusa_tempos_incompletos_ou_fora_de_ordem(self):
        for texto in ("[0:00] Oi.\nSem tempo.", "[0:05] Oi.\n[0:03] Tchau.", "[0:00]"):
            with self.subTest(texto), self.assertRaises(ValueError):
                separar_tempos(texto)

    def test_arquivo_ausente_ou_vazio_da_mensagem_clara(self):
        with tempfile.TemporaryDirectory() as pasta:
            vazio = Path(pasta) / "vazio.txt"
            vazio.write_text(" \n")
            with self.assertRaisesRegex(SystemExit, "vazio"):
                ler(vazio)
            with self.assertRaisesRegex(SystemExit, "abrir"):
                ler(Path(pasta) / "nada.txt")


if __name__ == "__main__":
    unittest.main()
