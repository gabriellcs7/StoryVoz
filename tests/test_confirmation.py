import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class ConfirmacaoTest(unittest.TestCase):
    """Nenhum script usa o Voice Studio sem a pessoa ter respondido à pergunta."""

    def rodar(self, script, *argumentos):
        with tempfile.TemporaryDirectory() as pasta:
            roteiro = Path(pasta) / "roteiro.txt"
            roteiro.write_text("Olá.", encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPTS / script), str(roteiro), *argumentos],
                capture_output=True, encoding="utf-8", cwd=pasta)

    def test_pergunta_aparece(self):
        for script, extras in (("generate_audio.py", ["--ferramenta", "voicestudio", "--descricao", "male"]),
                               ("narrate.py", []),
                               ("narrate_batch.py", ["--pasta", "saidas"]),
                               ("clone_voice.py", ["--autorizado"])):
            with self.subTest(script):
                resultado = self.rodar(script, *extras)
                self.assertEqual(resultado.returncode, 1)
                self.assertIn("Você quer mesmo usar o Voice Studio?", resultado.stderr)

    def test_aceita_so_uma_voz(self):
        resultado = self.rodar("narrate.py", "--confirmar", "--padrao", "young-male",
                               "--voz", "Minha Voz")
        self.assertIn("só uma voz", resultado.stderr)

    def test_amostra_precisa_do_texto(self):
        resultado = self.rodar("narrate.py", "--confirmar", "--amostra", "x.wav")
        self.assertIn("--texto-amostra juntos", resultado.stderr)

    def test_refazer_precisa_da_narracao_anterior(self):
        resultado = self.rodar("narrate.py", "--confirmar", "--refazer", "1")
        self.assertIn("--aproveitar", resultado.stderr)
        resultado = self.rodar("narrate.py", "--confirmar", "--refazer", "1",
                               "--aproveitar", "nada.mp3")
        self.assertIn("Não encontrei as frases guardadas", resultado.stderr)

    def test_trocar_versao_nao_usa_o_voice_studio(self):
        resultado = self.rodar("narrate.py", "--aproveitar", "nada.mp3",
                               "--escolher", "1:2")
        self.assertIn("Não encontrei as frases guardadas", resultado.stderr)

    def test_elevenlabs_continua_avisando_dos_creditos(self):
        self.assertIn("gastar créditos", self.rodar("generate_audio.py", "--voz", "abc").stderr)


if __name__ == "__main__":
    unittest.main()
