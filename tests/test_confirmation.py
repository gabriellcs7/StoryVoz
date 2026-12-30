import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class ConfirmationTest(unittest.TestCase):
    """No script uses Voice Studio unless the person has answered the question."""

    def run_script(self, script, *arguments):
        with tempfile.TemporaryDirectory() as folder:
            script_path = Path(folder) / "script.txt"
            script_path.write_text("Olá.", encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPTS / script), str(script_path), *arguments],
                capture_output=True, encoding="utf-8", cwd=folder)

    def test_question_is_shown(self):
        for script, extras in (("generate_audio.py", ["--tool", "voicestudio", "--description", "male"]),
                               ("narrate.py", []),
                               ("narrate_batch.py", ["--folder", "outputs"]),
                               ("clone_voice.py", ["--authorized"])):
            with self.subTest(script):
                result = self.run_script(script, *extras)
                self.assertEqual(result.returncode, 1)
                self.assertIn("Do you really want to use Voice Studio?", result.stderr)

    def test_accepts_only_one_voice(self):
        result = self.run_script("narrate.py", "--confirm", "--preset", "young-male",
                          "--voice", "Minha Voz")
        self.assertIn("only one voice", result.stderr)

    def test_sample_needs_its_text(self):
        result = self.run_script("narrate.py", "--confirm", "--sample", "x.wav")
        self.assertIn("--sample-text together", result.stderr)

    def test_redo_needs_the_previous_narration(self):
        result = self.run_script("narrate.py", "--confirm", "--redo", "1")
        self.assertIn("--reuse", result.stderr)
        result = self.run_script("narrate.py", "--confirm", "--redo", "1",
                          "--reuse", "missing.mp3")
        self.assertIn("The saved phrases for this narration were not found", result.stderr)

    def test_changing_versions_does_not_use_voice_studio(self):
        result = self.run_script("narrate.py", "--reuse", "missing.mp3",
                          "--choose", "1:2")
        self.assertIn("The saved phrases for this narration were not found", result.stderr)

    def test_elevenlabs_still_warns_about_credits(self):
        self.assertIn("spend credits", self.run_script("generate_audio.py", "--voice", "abc").stderr)


if __name__ == "__main__":
    unittest.main()
