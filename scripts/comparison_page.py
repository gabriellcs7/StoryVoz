"""Creates an HTML page to listen to the voices and compare them."""
import argparse
import html
import json
import sys


def cartao(voz):
    nome = html.escape(str(voz.get("name") or "No name"))
    detalhes = ", ".join(
        html.escape(str(voz[campo]))
        for campo in ("gender", "age", "accent", "descriptive") if voz.get(campo)
    )
    link = str(voz.get("preview_url") or "")
    if link.startswith("https://"):
        audio = f'<audio controls preload="none" src="{html.escape(link)}"></audio>'
    else:
        audio = f"<p>No sample.</p>"
    origem = "Sample: " + html.escape(str(voz.get("sample_source") or "unknown"))
    return f"<section><h2>{nome}</h2><p>{detalhes}</p>{audio}<p>{origem}</p></section>"


def montar_pagina(vozes):
    cartoes = "\n".join(cartao(voz) for voz in vozes)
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
{cartoes}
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

    with open(args.file, encoding="utf-8-sig") as arquivo:
        vozes = json.load(arquivo)
    if not vozes:
        sys.exit("No voices in the file.")
    with open(args.output, "w", encoding="utf-8") as arquivo:
        arquivo.write(montar_pagina(vozes))
    print(f"Page saved to {args.output}")


if __name__ == "__main__":
    main()
