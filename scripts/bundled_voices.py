"""Lists the voices that come with the skill."""
import json
import sys
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "voices"
FIRST = "young-female"


def load():
    return json.loads((FOLDER / "voices.json").read_text(encoding="utf-8"))


def sample(name):
    """The audio of the voice and the text spoken in it."""
    voice = load()[name]
    return FOLDER / voice["file"], voice["text"]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for name, voice in load().items():
        print(f"{name} ({voice['tone']}): {FOLDER / voice['file']}")


if __name__ == "__main__":
    main()
