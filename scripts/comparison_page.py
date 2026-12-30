"""Creates an HTML page to listen to the voices and compare them."""
import argparse
import html
import json
import sys


def card(voice):
    name = html.escape(str(voice.get("name") or "No name"))
    details = ", ".join(
        html.escape(str(voice[field]))
        for field in ("gender", "age", "accent", "descriptive") if voice.get(field)
    )
    link = str(voice.get("preview_url") or "")
    if link.startswith("https://"):
        audio = f'<audio controls preload="none" src="{html.escape(link)}"></audio>'
    else:
        audio = f"<p>No sample.</p>"
    source = "Sample: " + html.escape(str(voice.get("sample_source") or "unknown"))
    return f"<section><h2>{name}</h2><p>{details}</p>{audio}<p>{source}</p></section>"


def build_page(voices):
    cards = "\n".join(card(voice) for voice in voices)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>StoryVoz: Compare voices</title>
<style>
body {{ font-family: sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem; }}
section {{ border: 1px solid #ccc; border-radius: 8px; padding: 0 1rem; margin-bottom: 1rem; }}
audio {{ width: 100%; }}
</style>
</head>
<body>
<h1>Compare voices</h1>
{cards}
</body>
</html>
"""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="JSON saved by search_voices.py --output")
    parser.add_argument("--output", default="voices.html")
    args = parser.parse_args()

    with open(args.file, encoding="utf-8-sig") as file:
        voices = json.load(file)
    if not voices:
        sys.exit("No voices in the file.")
    with open(args.output, "w", encoding="utf-8") as file:
        file.write(build_page(voices))
    print(f"Page saved to {args.output}")


if __name__ == "__main__":
    main()
