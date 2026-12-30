import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
GUIAS = [RAIZ / "SKILL.md", *sorted((RAIZ / "references").rglob("*.md"))]
INGLES = RAIZ / "references" / "en"


class SkillTest(unittest.TestCase):
    """O que as IAs exigem para aceitar a skill: https://agentskills.io/specification"""

    def test_cabecalho_segue_o_padrao_aberto(self):
        texto = (RAIZ / "SKILL.md").read_text(encoding="utf-8")
        cabecalho = re.match(r"---\n(.*?)\n---\n", texto, re.S).group(1)
        campos = dict(linha.split(": ", 1) for linha in cabecalho.splitlines())
        self.assertEqual(set(campos), {"name", "description"})
        self.assertRegex(campos["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(campos["description"]), 1024)
        # Dois-pontos no meio quebram o YAML; "<" e ">" são recusados por algumas IAs.
        self.assertNotRegex(campos["description"], r": |[<>]")

    def test_links_dos_guias_existem(self):
        for guia in GUIAS + [RAIZ / "README.md", RAIZ / "INSTALAR.md", RAIZ / "INSTALL.md",
                             RAIZ / "vozes/LEIA-ME.md"]:
            for destino in re.findall(r"\]\((?!http)([^)#]+)", guia.read_text(encoding="utf-8")):
                self.assertTrue((guia.parent / destino).exists(), f"{guia.name}: {destino}")

    def test_instrucoes_servem_para_qualquer_ia(self):
        for arquivo in GUIAS + sorted((RAIZ / "scripts").glob("*.py")):
            self.assertNotIn("claude", arquivo.read_text(encoding="utf-8").lower(), arquivo.name)

    def test_cada_guia_tem_a_versao_em_ingles(self):
        pares = {g.name: g for g in GUIAS if g.parent != INGLES}
        pares["guide.md"] = pares.pop("SKILL.md")
        self.assertEqual({g.name for g in INGLES.glob("*.md")}, set(pares))
        for nome, portugues in pares.items():
            with self.subTest(nome):
                self.assertEqual(comandos(INGLES / nome) - {"lingua.py"}, comandos(portugues))


def comandos(guia):
    """Scripts e opções citados; em inglês, o idioma da narração aparece a mais."""
    texto = guia.read_text(encoding="utf-8")
    return set(re.findall(r"\b\w+\.py\b|--[a-z]+(?:-[a-z]+)*", texto)) - {"--idioma"}


if __name__ == "__main__":
    unittest.main()
