"""Pronunciation dictionary: how to say names, acronyms and difficult words."""
import argparse
import json
import re
import sys
from pathlib import Path

# Kept in the person's folder, outside the skill and the repository.
PATH = Path.home() / ".storyvoz" / "pronunciation.json"
# In Portuguese, several Libra voices say "skill" like "que eu"; this way they all get it right.
LIBRA = {"skill": "isquíl", "skills": "isquíls"}


def load(path=PATH):
    old_path = Path(path).with_name("pronuncia.json")    # name used until December 2026
    if old_path.exists() and not Path(path).exists():
        path = old_path
    try:
        with open(path, encoding="utf-8-sig") as file:
            data = json.load(file)
    except FileNotFoundError:
        return {}
    if not isinstance(data, dict):
        raise ValueError("the dictionary must be a JSON object")
    return data


def for_language(dictionary, language):
    """What applies to a language: the words taught for all of them and the ones only for it."""
    common = {written: spoken for written, spoken in dictionary.items() if isinstance(spoken, str)}
    specific = dictionary.get(language)
    if not isinstance(specific, dict):
        return common
    taught = {written.lower() for written in specific}
    return {**{w: s for w, s in common.items() if w.lower() not in taught}, **specific}


def for_libra(dictionary, language):
    """Adds the Libra corrections; what the person taught takes priority."""
    if language != "pt":
        return dictionary
    taught = {written.lower() for written in dictionary}
    return {**{e: spoken for e, spoken in LIBRA.items() if e not in taught}, **dictionary}


def save(dictionary, path=PATH):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(dictionary, file, ensure_ascii=False, indent=2)


def apply(text, dictionary):
    """Replaces whole words, ignoring case, in a single pass."""
    if not dictionary:
        return text
    spoken_forms = {written.lower(): spoken for written, spoken in dictionary.items()}
    # Longest first, so "Story Voz" comes before "Voz".
    options = "|".join(re.escape(e) for e in sorted(spoken_forms, key=len, reverse=True))
    pattern = re.compile(rf"(?<!\w)(?:{options})(?!\w)", re.IGNORECASE)
    return pattern.sub(lambda m: spoken_forms.get(m.group(0).lower(), m.group(0)), text)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    add_action = actions.add_parser("add", help="teaches a pronunciation")
    add_action.add_argument("written")
    add_action.add_argument("spoken")
    remove_action = actions.add_parser("remove")
    remove_action.add_argument("written")
    for action in (add_action, remove_action):
        action.add_argument("--language", choices=["pt", "en", "es", "fr", "it"],
                            help="only for narrations in this language (default: all)")
    actions.add_parser("list")
    args = parser.parse_args()

    dictionary = load()
    if args.action == "list":
        for written, spoken in dictionary.items():
            if isinstance(spoken, dict):
                for word, sound in spoken.items():
                    print(f"{word} -> {sound} (only in {written})")
            else:
                print(f"{written} -> {spoken}")
        if not dictionary:
            print("The dictionary is empty.")
        return
    written = args.written.strip()
    if not written:
        sys.exit("Give the word.")
    words = dictionary.setdefault(args.language, {}) if args.language else dictionary
    previous = [w for w, spoken in words.items()
                if w.lower() == written.lower() and isinstance(spoken, str)]
    for word in previous:
        del words[word]
    if args.action == "add":
        words[written] = args.spoken
    elif not previous:
        where = f' for "{args.language}"' if args.language else ""
        sys.exit(f'"{written}" is not in the dictionary{where}.')
    if args.language and not words:
        del dictionary[args.language]
    save(dictionary)
    print("Dictionary updated.")


if __name__ == "__main__":
    main()
