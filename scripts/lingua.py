"""Escolhe a língua das mensagens dos scripts: pt (português) ou en (inglês).

Choose the language of the script messages: pt (Portuguese) or en (English).
"""
import argparse
import json
import os
import sys
from pathlib import Path

LINGUAS = ("pt", "en")
CAMINHO = Path.home() / ".storyvoz" / "lingua.txt"
TRADUCOES = Path(__file__).with_name("en.json")


def atual():
    """A variável STORYVOZ_LANG vale mais que a escolha guardada."""
    escolhida = os.environ.get("STORYVOZ_LANG")
    if not escolhida:
        try:
            escolhida = CAMINHO.read_text(encoding="utf-8").strip()
        except OSError:
            escolhida = "pt"
    return escolhida if escolhida in LINGUAS else "pt"


FRASES = json.loads(TRADUCOES.read_text(encoding="utf-8")) if atual() == "en" else {}


def tr(texto, **dados):
    """Traduz e preenche a mensagem. O texto em português é a chave da tradução."""
    texto = FRASES.get(texto, texto)
    return texto.format(**dados) if dados else texto


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lingua", nargs="?", choices=LINGUAS)
    escolhida = parser.parse_args().lingua
    if escolhida:
        CAMINHO.parent.mkdir(parents=True, exist_ok=True)
        CAMINHO.write_text(escolhida, encoding="utf-8")
    print(escolhida or atual())


if __name__ == "__main__":
    main()
