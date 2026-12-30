"""The person's preferences, to avoid asking the same things for every video."""
import argparse
import json
import sys
from pathlib import Path

# Kept in the person's folder, outside the skill and the repository.
PATH = Path.home() / ".storyvoz" / "preferences.json"
FIELDS = {
    "tool": "libra, gemini, voicestudio or elevenlabs",
    "voice": "young-female, omar, Puck, a profile name or a voice ID",
    "language": "pt, en, es, fr or it",
    "platform": "for example, Reels",
    "duration": "in seconds",
    "tone": "for example, cheerful",
    "pace": "slow, normal or fast",
    "audience": "who the videos are for",
    "commercial": "yes or no",
}
OPTIONS = {
    "tool": ("libra", "gemini", "voicestudio", "elevenlabs"),
    "language": ("pt", "en", "es", "fr", "it"),
    "pace": ("slow", "normal", "fast"),
    "commercial": ("yes", "no"),
}
# How the choices were saved until December 2026, in Portuguese.
OLD_NAMES = {"ferramenta": "tool", "voz": "voice", "idioma": "language", "plataforma": "platform",
             "duracao": "duration", "tom": "tone", "ritmo": "pace", "publico": "audience",
             "comercial": "commercial", "lento": "slow", "rapido": "fast", "sim": "yes", "não": "no",
             "feminina-jovem": "young-female", "feminina-aguda": "bright-female",
             "masculina-jovem": "young-male", "masculina-adulta": "adult-male"}


def load(path=PATH):
    old_path = Path(path).with_name("preferencias.json")
    if old_path.exists() and not Path(path).exists():
        return {OLD_NAMES.get(field, field): OLD_NAMES.get(value, value)
                for field, value in load(old_path).items()}
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict):
        raise ValueError("the file must be a JSON object")
    return data


def save(data, path=PATH):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def parse(item):
    """Turns "field=value" into a pair, refusing what the skill doesn't use."""
    field, equals, value = item.partition("=")
    field, value = field.strip().lower(), value.strip()
    if field not in FIELDS or not equals or not value:
        raise ValueError(f'"{item}" is not valid. Use field=value, with one of these fields: '
                         + ", ".join(FIELDS))
    if field in OPTIONS:
        value = value.lower()
        if value not in OPTIONS[field]:
            raise ValueError(f"{field} accepts: {FIELDS[field]}")
    if field == "duration" and not (value.isdecimal() and int(value) > 0):
        raise ValueError("duration must be a number of seconds")
    return field, value


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("show")
    add_phrase = actions.add_parser("save", help="fields: " + ", ".join(FIELDS))
    add_phrase.add_argument("items", nargs="+", metavar="field=value")
    forget_action = actions.add_parser("forget", help="deletes the given fields, or everything")
    forget_action.add_argument("fields", nargs="*")
    args = parser.parse_args()

    try:
        data = load()
        if args.action == "save":
            data.update(parse(item) for item in args.items)
            save(data)
        elif args.action == "forget":
            for field in args.fields or list(data):
                data.pop(field, None)
            save(data)
    except (OSError, ValueError) as error:
        sys.exit(f"Could not use the preferences: {error}")
    for field, value in data.items():
        print(f"{field}: {value}")
    if not data:
        print("No preferences saved.")


if __name__ == "__main__":
    main()
