"""Searches for voices in the ElevenLabs library (GET /v1/shared-voices)."""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

URL = "https://api.elevenlabs.io/v1/shared-voices"
LANGUAGES = {
    "pt": "Portuguese", "en": "English", "es": "Spanish",
    "fr": "French", "it": "Italian",
}
FIELDS = (
    "voice_id", "name", "gender", "age", "accent", "locale", "descriptive",
    "use_case", "description", "preview_url", "free_users_allowed", "rate",
)


def build_url(language="pt", locale=None, gender=None, age=None,
              search=None, count=20):
    if locale is None:
        locale = "pt-BR" if language == "pt" else ""
    parameters = {
        "language": language,
        "locale": locale,
        "gender": gender,
        "age": age,
        "search": search,
        "page_size": count,
        "sort": "usage_character_count_1y",
    }
    filled = {key: value for key, value in parameters.items() if value}
    return f"{URL}?{urllib.parse.urlencode(filled)}"


def samples_in_language(voice, language):
    """Verified samples in the language that have a link to listen."""
    return [
        item for item in voice.get("verified_languages") or []
        if item.get("language") == language and item.get("preview_url")
    ]


def choose_sample(voice, language="pt", locale=None):
    """Returns (link, source): prefers the requested locale, then the language."""
    if locale is None:
        locale = "pt-BR" if language == "pt" else ""
    samples = samples_in_language(voice, language)
    for item in samples:
        if locale and (item.get("locale") or "").lower().replace("_", "-") == locale.lower():
            return item["preview_url"], locale
    if samples:
        return samples[0]["preview_url"], language
    return voice.get("preview_url"), "main"


def summarize(response, language="pt", locale=None):
    summary = []
    for voice in response["voices"]:
        item = {field: voice.get(field) for field in FIELDS}
        item["preview_url"], item["sample_source"] = choose_sample(voice, language, locale)
        summary.append(item)
    return summary


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=LANGUAGES, default="pt")
    parser.add_argument("--locale", help='for example: en-US; use "" for no filter')
    parser.add_argument("--gender", choices=["male", "female"])
    parser.add_argument("--age", help="for example: young")
    parser.add_argument("--search", help="free text")
    parser.add_argument("--limit", type=int, default=20, help="maximum 100")
    parser.add_argument("--output", help="saves the result to a JSON file")
    args = parser.parse_args()
    if not 1 <= args.limit <= 100:
        parser.error("--limit must be between 1 and 100")

    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("Set the ELEVENLABS_API_KEY environment variable.")

    url = build_url(args.language, args.locale, args.gender, args.age,
                    args.search, args.limit)
    request = urllib.request.Request(url, headers={"xi-api-key": key})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        sys.exit(f"ElevenLabs refused the search (HTTP {error.code}).")
    except OSError as error:    # no connection, dropped connection or timeout
        sys.exit(f"Could not connect: {error}")

    result = json.dumps(summarize(data, args.language, args.locale), ensure_ascii=False, indent=2)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as file:
            file.write(result)
        print(f"Result saved to {args.output}")
    else:
        print(result)


if __name__ == "__main__":
    main()
