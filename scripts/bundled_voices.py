"""Lista as vozes que vêm com a skill."""
import json
import sys
from pathlib import Path

from lingua import tr

PASTA = Path(__file__).resolve().parents[1] / "voices"
PRIMEIRA = "young-female"


def carregar():
    return json.loads((PASTA / "voices.json").read_text(encoding="utf-8"))


def amostra(nome):
    """O áudio da voz e o texto falado nele."""
    voz = carregar()[nome]
    return PASTA / voz["file"], voz["text"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for nome, voz in carregar().items():
        print(f"{nome} ({tr(voz['tone'])}): {PASTA / voz['file']}")


if __name__ == "__main__":
    main()
