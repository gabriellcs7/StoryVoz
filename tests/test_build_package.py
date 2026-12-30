import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_package


class EmpacotarTest(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        self.pasta = Path(temporaria.name)
        build_package.empacotar(self.pasta / "storyvoz.zip")
        with zipfile.ZipFile(self.pasta / "storyvoz.zip") as pacote:
            pacote.extractall(self.pasta)
        self.skill = self.pasta / "storyvoz"

    def test_so_leva_texto_e_codigo(self):
        arquivos = [a for a in self.skill.rglob("*") if a.is_file()]
        self.assertEqual({a.suffix for a in arquivos}, {".json", ".md", ".py", ".txt"})
        self.assertLess(sum(a.stat().st_size for a in arquivos), 500_000)

    def test_links_da_skill_estao_no_pacote(self):
        texto = (self.skill / "SKILL.md").read_text(encoding="utf-8")
        for destino in re.findall(r"\]\((?!http)([^)#]+)", texto):
            self.assertTrue((self.skill / destino).is_file(), destino)

    def test_scripts_do_pacote_rodam_sozinhos(self):
        (self.pasta / "r.txt").write_text("Oi. Tudo bem com você?", encoding="utf-8")
        for comando in (["estimate_duration.py", "../r.txt"],
                        ["generate_captions.py", "../r.txt", "--duration", "5", "--output", "../l.srt"]):
            subprocess.run([sys.executable, f"scripts/{comando[0]}", *comando[1:]],
                           cwd=self.skill, check=True, capture_output=True)
        self.assertIn("-->", (self.pasta / "l.srt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
