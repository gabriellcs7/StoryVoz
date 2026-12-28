import hashlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import libra


class Resposta(io.BytesIO):
    def __init__(self, conteudo, status):
        super().__init__(conteudo)
        self.status = status


class LibraTest(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.pasta = Path(temporaria.name)
        self.dados = {"tamanho": 6, "sha256": hashlib.sha256(b"abcdef").hexdigest()}

    def test_quatro_vozes_de_cada(self):
        generos = [voz["genero"] for voz in libra.carregar_vozes().values()]
        self.assertEqual((generos.count("male"), generos.count("female")), (4, 4))

    def test_toda_voz_tem_amostras(self):
        for nome in libra.carregar_vozes():
            for idioma in ("pt", "en"):
                self.assertTrue((libra.VOZES / f"{nome}-{idioma}.mp3").is_file())

    def test_continua_o_download_de_onde_parou(self):
        (self.pasta / "x.bin.parcial").write_bytes(b"abc")
        with mock.patch("libra.urllib.request.urlopen", return_value=Resposta(b"def", 206)) as abrir:
            libra.baixar_arquivo("x.bin", self.dados, self.pasta)
        self.assertEqual(abrir.call_args[0][0].get_header("Range"), "bytes=3-")
        self.assertEqual((self.pasta / "x.bin").read_bytes(), b"abcdef")

    def test_recomeca_se_o_servidor_mandar_tudo(self):
        (self.pasta / "x.bin.parcial").write_bytes(b"abc")
        with mock.patch("libra.urllib.request.urlopen", return_value=Resposta(b"abcdef", 200)):
            libra.baixar_arquivo("x.bin", self.dados, self.pasta)
        self.assertEqual((self.pasta / "x.bin").read_bytes(), b"abcdef")

    def test_descarta_arquivo_diferente(self):
        with mock.patch("libra.urllib.request.urlopen", return_value=Resposta(b"trocar", 200)):
            with self.assertRaisesRegex(ValueError, "diferente"):
                libra.baixar_arquivo("x.bin", self.dados, self.pasta)
        self.assertEqual(list(self.pasta.iterdir()), [])

    def test_arquivo_incompleto_conta_como_faltando(self):
        with mock.patch.object(libra, "ARQUIVOS", {"x.bin": self.dados}):
            self.assertEqual(libra.faltando(self.pasta), ["x.bin"])
            (self.pasta / "x.bin").write_bytes(b"abc")
            self.assertEqual(libra.faltando(self.pasta), ["x.bin"])
            (self.pasta / "x.bin").write_bytes(b"abcdef")
            self.assertEqual(libra.faltando(self.pasta), [])


if __name__ == "__main__":
    unittest.main()
