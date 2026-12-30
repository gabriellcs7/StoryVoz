"""Lista as vozes que vêm com a skill."""
import json
import sys
from pathlib import Path

from lingua import tr

PASTA = Path(__file__).resolve().parents[1] / "vozes"
PRIMEIRA = "feminina-jovem"


def carregar():
    return json.loads((PASTA / "vozes.json").read_text(encoding="utf-8"))


def amostra(nome):
    """O áudio da voz e o texto falado nele."""
    voz = carregar()[nome]
    return PASTA / voz["arquivo"], voz["texto"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for nome, voz in carregar().items():
        print(f"{nome} ({tr(voz['combina'])}): {PASTA / voz['arquivo']}")


if __name__ == "__main__":
    main()
