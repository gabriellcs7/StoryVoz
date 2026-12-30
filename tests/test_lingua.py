import ast
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))
import estimate_duration
import lingua
import versions_page

INGLES = json.loads(lingua.TRADUCOES.read_text(encoding="utf-8"))


def mensagens():
    """Tudo o que os scripts passam para tr()."""
    for arquivo in (RAIZ / "scripts").glob("*.py"):
        arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
        for no in ast.walk(arvore):
            if isinstance(no, ast.Call) and getattr(no.func, "id", "") == "tr":
                texto = no.args[0]
                if isinstance(texto, ast.Constant):
                    yield texto.value
                elif getattr(texto, "id", "") == "__doc__":
                    yield ast.get_docstring(arvore, clean=False)
    yield from versions_page.FALAS
    for catalogo in ("voices/voices.json", "voices/libra/voices.json"):
        for voz in json.loads((RAIZ / catalogo).read_text(encoding="utf-8")).values():
            yield voz["tone"]


def rodar(*comando, **ambiente):
    return subprocess.run([sys.executable, *map(str, comando)], capture_output=True, text=True,
                          encoding="utf-8", env={**os.environ, **ambiente})


class LinguaTest(unittest.TestCase):
    def test_toda_mensagem_tem_ingles(self):
        self.assertEqual([m for m in mensagens() if m not in INGLES], [])

    def test_o_ingles_usa_os_mesmos_dados(self):
        for portugues, ingles in INGLES.items():
            with self.subTest(portugues):
                self.assertEqual(sorted(re.findall(r"\{.*?\}", portugues)),
                                 sorted(re.findall(r"\{.*?\}", ingles)))

    def test_a_variavel_vale_mais_que_a_escolha_guardada(self):
        with tempfile.TemporaryDirectory() as pasta:
            guardada = Path(pasta, "lingua.txt")
            with mock.patch.object(lingua, "CAMINHO", guardada), \
                    mock.patch.dict(os.environ, {"STORYVOZ_LANG": ""}):
                self.assertEqual(lingua.atual(), "pt")
                guardada.write_text("en", encoding="utf-8")
                self.assertEqual(lingua.atual(), "en")
                os.environ["STORYVOZ_LANG"] = "pt"
                self.assertEqual(lingua.atual(), "pt")

    def test_script_responde_em_ingles(self):
        with tempfile.TemporaryDirectory() as pasta:
            roteiro = Path(pasta, "script.txt")
            roteiro.write_text("one two three", encoding="utf-8")
            saida = rodar(estimate_duration.__file__, roteiro, STORYVOZ_LANG="en").stdout
        self.assertIn("3 words, about 1 second", saida)

    def test_pagina_em_ingles(self):
        codigo = ("import sys; sys.path.insert(0, sys.argv[1]); import versions_page as p; "
                  "print(p.montar_pagina({'frases': {'1': {'escolhida': 1, 'frase': 'Hi', "
                  "'versoes': [{'arquivo': 'a.wav', 'problemas': []}]}}}, 'x.mp3', str))")
        pagina = rodar("-c", codigo, RAIZ / "scripts", STORYVOZ_LANG="en", PYTHONUTF8="1").stdout
        self.assertIn('<html lang="en">', pagina)
        self.assertIn("Version 1 (in use)", pagina)
        self.assertNotRegex(pagina, "Escolha|Copiar|versão")


if __name__ == "__main__":
    unittest.main()
