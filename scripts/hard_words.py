"""Finds the words that the voice may mispronounce, before recording."""
import argparse
import re
import sys

import pronunciation
import script

# English words common in videos whose spelling alone doesn't give them away.
ENGLISH = set(
    "cache code creator designer drive easter engine feature file frame gamer home house "
    "influencer iphone lead like live mouse offline online page premium reels release remote "
    "review reviews shorts site smartphone store stories streamer template theme trailer update "
    "updates upgrade videogame".split())
# Loanwords that are already common in each language.
KNOWN = {
    "en": "café clichés cliché fiancé fiancée",
    "pt": "app apps chat e-mail email game games google internet live lives marketing notebook "
          "online podcast post premium show site sites tv web",
    "es": "app chat email google internet marketing online podcast post premium show tv web",
    "fr": "code email google marketing online page parking podcast premium site smartphone "
          "template theme tv web week-end",
    "it": "app bar chat computer email film google internet marketing online podcast post "
          "premium smartphone sport tv web",
}
# Spellings that native words of each language don't have.
FOREIGN = {
    "en": r"[^\x00-\x7f]",
    "pt": r"[kwy]|sh|^th|th$|ck|ee[kpt]|ee$|oo[dkmt]|([bdfglmnptvz])\1|[bcdfghjpqtv]$"
          r"|^s[bcdfglmnpqtv]",
    "es": r"[kw]|sh|th|ph|ck|ee[kpt]|oo[dkmt]|([bdfgmpstvz])\1|[fghmpqtv]$|^s[bcdfglmnpqtv]",
    "fr": r"w|sh|ee|oo[dkmt]|ing$",
    "it": r"[jkwxy]|sh|th|ph|ck|ee[kpt]|oo[dkmt]|...[bcdfghmpqstv]$",
}
WORD = re.compile(r"(?:https?://|www\.)\S+|[@#]\w+|(?:[^\W\d_]\.){2,}|[^\W\d_]+(?:-[^\W\d_]+)*")


def classify(word, language):
    """Returns why the word is hard, or None."""
    if word[0] in "@#" or "/" in word or word.startswith("www."):
        return "link or tag"
    lower = word.lower()
    if lower in KNOWN[language].split():
        return None
    if "." in word or re.fullmatch(r"[A-Z]{2,5}s?", word):
        return "acronym"
    if re.search(FOREIGN[language], lower) or (language != "en" and lower in ENGLISH):
        return "foreign"
    return None


def find(text, language="pt", dictionary=None):
    """Returns pairs (expression, reason), without repetition and without taught words."""
    found = {}
    for line in text.splitlines():
        # Taught words are already solved: they become a barrier between the others.
        line = pronunciation.apply(line, {written: "|" for written in dictionary or {}})
        shouting = line == line.upper()
        previous_end, last = None, None
        for match in WORD.finditer(line):
            word = match.group()
            reason = classify(word.lower() if shouting else word, language)
            if reason == "foreign" and last and line[previous_end:match.start()] == " ":
                found.pop(last, None)
                word = f"{last} {word}"    # "easter egg" is a single expression
            if reason:
                found.setdefault(word, reason)
            last, previous_end = (word, match.end()) if reason == "foreign" else (None, None)
    return list(found.items())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="script as text (UTF-8)")
    parser.add_argument("--language", choices=FOREIGN, default="pt")
    args = parser.parse_args()

    text = script.read(args.file)
    try:
        dictionary = pronunciation.for_language(pronunciation.load(), args.language)
    except (OSError, ValueError) as error:
        sys.exit(f"Could not read {pronunciation.PATH}: {error}")
    words = find(text, args.language, dictionary)
    for word, reason in words:
        print(f"{word}: {reason}")
    print("Teach these words with pronunciation.py before recording, or listen to them closely."
          if words else "No hard words found.")


if __name__ == "__main__":
    main()
