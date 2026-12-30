"""Gera uma página HTML para ouvir e comparar as vozes."""
import argparse
import html
import json
import sys

from lingua import tr


def cartao(voz):
    nome = html.escape(str(voz.get("name") or tr("Sem nome")))
    detalhes = ", ".join(
        html.escape(str(voz[campo]))
        for campo in ("gender", "age", "accent", "descriptive") if voz.get(campo)
    )
    link = str(voz.get("preview_url") or "")
    if link.startswith("https://"):
        audio = f'<audio controls preload="none" src="{html.escape(link)}"></audio>'
    else:
        audio = f"<p>{tr('Sem amostra.')}</p>"
    origem = tr("Amostra: ") + html.escape(str(voz.get("origem_amostra") or tr("desconhecida")))
    return f"<section><h2>{nome}</h2><p>{detalhes}</p>{audio}<p>{origem}</p></section>"


def montar_pagina(vozes):
    cartoes = "\n".join(cartao(voz) for voz in vozes)
    return f"""<!DOCTYPE html>
<html lang="{tr('pt-BR')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>StoryVoz: {tr('Comparar vozes')}</title>
<style>
body {{ font-family: sans-serif; max-width: 40rem; margin: 2rem auto; padding: 0 1rem; }}
section {{ border: 1px solid #ccc; border-radius: 8px; padding: 0 1rem; margin-bottom: 1rem; }}
audio {{ width: 100%; }}
</style>
</head>
<body>
<h1>{tr('Comparar vozes')}</h1>
{cartoes}
</body>
</html>
"""


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    parser.add_argument("arquivo", help=tr("JSON salvo por search_voices.py --saida"))
    parser.add_argument("--saida", default="vozes.html")
    args = parser.parse_args()

    with open(args.arquivo, encoding="utf-8-sig") as arquivo:
        vozes = json.load(arquivo)
    if not vozes:
        sys.exit(tr("Nenhuma voz no arquivo."))
    with open(args.saida, "w", encoding="utf-8") as arquivo:
        arquivo.write(montar_pagina(vozes))
    print(tr("Página salva em {pagina}", pagina=args.saida))


if __name__ == "__main__":
    main()
