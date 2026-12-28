"""Busca vozes na biblioteca da ElevenLabs (GET /v1/shared-voices)."""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

URL = "https://api.elevenlabs.io/v1/shared-voices"
IDIOMAS = {
    "pt": "português", "en": "inglês", "es": "espanhol",
    "fr": "francês", "it": "italiano",
}
CAMPOS = (
    "voice_id", "name", "gender", "age", "accent", "locale", "descriptive",
    "use_case", "description", "preview_url", "free_users_allowed", "rate",
)


def montar_url(idioma="pt", sotaque_local=None, genero=None, idade=None,
               busca=None, quantidade=20):
    if sotaque_local is None:
        sotaque_local = "pt-BR" if idioma == "pt" else ""
    parametros = {
        "language": idioma,
        "locale": sotaque_local,
        "gender": genero,
        "age": idade,
        "search": busca,
        "page_size": quantidade,
        "sort": "usage_character_count_1y",
    }
    preenchidos = {chave: valor for chave, valor in parametros.items() if valor}
    return f"{URL}?{urllib.parse.urlencode(preenchidos)}"


def amostras_no_idioma(voz, idioma):
    """Amostras verificadas no idioma que têm link para ouvir."""
    return [
        item for item in voz.get("verified_languages") or []
        if item.get("language") == idioma and item.get("preview_url")
    ]


def escolher_amostra(voz, idioma="pt", local=None):
    """Devolve (link, origem): prefere o local pedido, depois o idioma."""
    if local is None:
        local = "pt-BR" if idioma == "pt" else ""
    amostras = amostras_no_idioma(voz, idioma)
    for item in amostras:
        if local and (item.get("locale") or "").lower().replace("_", "-") == local.lower():
            return item["preview_url"], local
    if amostras:
        return amostras[0]["preview_url"], idioma
    return voz.get("preview_url"), "principal"


def resumir(resposta, idioma="pt", local=None):
    resumo = []
    for voz in resposta["voices"]:
        item = {campo: voz.get(campo) for campo in CAMPOS}
        item["preview_url"], item["origem_amostra"] = escolher_amostra(voz, idioma, local)
        resumo.append(item)
    return resumo


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--idioma", choices=IDIOMAS, default="pt")
    parser.add_argument("--local", help='por exemplo: en-US; use "" para não filtrar')
    parser.add_argument("--genero", choices=["male", "female"])
    parser.add_argument("--idade", help="por exemplo: young")
    parser.add_argument("--busca", help="termo livre")
    parser.add_argument("--quantidade", type=int, default=20, help="máximo 100")
    parser.add_argument("--saida", help="salva o resultado em um arquivo JSON")
    args = parser.parse_args()
    if not 1 <= args.quantidade <= 100:
        parser.error("--quantidade deve estar entre 1 e 100")

    chave = os.environ.get("ELEVENLABS_API_KEY")
    if not chave:
        sys.exit("Defina a variável de ambiente ELEVENLABS_API_KEY.")

    url = montar_url(args.idioma, args.local, args.genero, args.idade,
                     args.busca, args.quantidade)
    pedido = urllib.request.Request(url, headers={"xi-api-key": chave})
    try:
        with urllib.request.urlopen(pedido, timeout=30) as resposta:
            dados = json.load(resposta)
    except urllib.error.HTTPError as erro:
        sys.exit(f"A ElevenLabs recusou a busca (HTTP {erro.code}).")
    except OSError as erro:    # sem conexão, conexão caída ou demora demais
        sys.exit(f"Não foi possível conectar: {erro}")

    resultado = json.dumps(resumir(dados, args.idioma, args.local), ensure_ascii=False, indent=2)
    if args.saida:
        with open(args.saida, "w", encoding="utf-8") as arquivo:
            arquivo.write(resultado)
        print(f"Resultado salvo em {args.saida}")
    else:
        print(resultado)


if __name__ == "__main__":
    main()
