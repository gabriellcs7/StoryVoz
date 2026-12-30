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
        for script, extras in (("generate_audio.py", ["--tool", "voicestudio", "--description", "male"]),
                               ("narrate.py", []),
                               ("narrate_batch.py", ["--folder", "saidas"]),
                               ("clone_voice.py", ["--authorized"])):
            with self.subTest(script):
                resultado = self.rodar(script, *extras)
                self.assertEqual(resultado.returncode, 1)
                self.assertIn("Do you really want to use Voice Studio?", resultado.stderr)

    def test_aceita_so_uma_voz(self):
        resultado = self.rodar("narrate.py", "--confirm", "--preset", "young-male",
                               "--voice", "Minha Voz")
        self.assertIn("only one voice", resultado.stderr)

    def test_amostra_precisa_do_texto(self):
        resultado = self.rodar("narrate.py", "--confirm", "--sample", "x.wav")
        self.assertIn("--sample-text together", resultado.stderr)

    def test_refazer_precisa_da_narracao_anterior(self):
        resultado = self.rodar("narrate.py", "--confirm", "--redo", "1")
        self.assertIn("--reuse", resultado.stderr)
        resultado = self.rodar("narrate.py", "--confirm", "--redo", "1",
                               "--reuse", "nada.mp3")
        self.assertIn("The saved phrases for this narration were not found", resultado.stderr)

    def test_trocar_versao_nao_usa_o_voice_studio(self):
        resultado = self.rodar("narrate.py", "--reuse", "nada.mp3",
                               "--choose", "1:2")
        self.assertIn("The saved phrases for this narration were not found", resultado.stderr)

    def test_elevenlabs_continua_avisando_dos_creditos(self):
        self.assertIn("spend credits", self.rodar("generate_audio.py", "--voice", "abc").stderr)


if __name__ == "__main__":
    unittest.main()
