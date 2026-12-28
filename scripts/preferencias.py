"""Preferências da pessoa, para não perguntar o mesmo a cada vídeo."""
import argparse
import json
import sys
from pathlib import Path

# Fica na pasta da pessoa, fora da skill e fora do repositório.
CAMINHO = Path.home() / ".storyvoz" / "preferencias.json"
CAMPOS = {
    "ferramenta": "libra, gemini, voicestudio ou elevenlabs",
    "voz": "feminina-jovem, omar, Puck, nome do perfil ou ID da voz",
    "idioma": "pt, en, es, fr ou it",
    "plataforma": "por exemplo, Reels",
    "duracao": "em segundos",
    "tom": "por exemplo, animado",
    "ritmo": "lento, normal ou rapido",
    "publico": "para quem são os vídeos",
    "comercial": "sim ou não",
}
OPCOES = {
    "ferramenta": ("libra", "gemini", "voicestudio", "elevenlabs"),
    "idioma": ("pt", "en", "es", "fr", "it"),
    "ritmo": ("lento", "normal", "rapido"),
    "comercial": ("sim", "não"),
}


def carregar(caminho=CAMINHO):
    try:
        dados = json.loads(Path(caminho).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}
    if not isinstance(dados, dict):
        raise ValueError("o arquivo deve ser um objeto JSON")
    return dados


def salvar(dados, caminho=CAMINHO):
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def interpretar(item):
    """Transforma "campo=valor" em par, recusando o que a skill não usa."""
    campo, igual, valor = item.partition("=")
    campo, valor = campo.strip().lower(), valor.strip()
    if campo not in CAMPOS or not igual or not valor:
        raise ValueError(f'"{item}" não serve. Use campo=valor, com um destes campos: '
                         + ", ".join(CAMPOS))
    if campo in OPCOES:
        valor = {"nao": "não", "rápido": "rapido"}.get(valor.lower(), valor.lower())
        if valor not in OPCOES[campo]:
            raise ValueError(f"{campo} aceita: {CAMPOS[campo]}")
    if campo == "duracao" and not (valor.isdecimal() and int(valor) > 0):
        raise ValueError("duracao deve ser um número de segundos")
    return campo, valor


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    acoes = parser.add_subparsers(dest="acao", required=True)
    acoes.add_parser("mostrar")
    guardar = acoes.add_parser("guardar", help="campos: " + ", ".join(CAMPOS))
    guardar.add_argument("itens", nargs="+", metavar="campo=valor")
    esquecer = acoes.add_parser("esquecer", help="apaga os campos informados, ou tudo")
    esquecer.add_argument("campos", nargs="*")
    args = parser.parse_args()

    try:
        dados = carregar()
        if args.acao == "guardar":
            dados.update(interpretar(item) for item in args.itens)
            salvar(dados)
        elif args.acao == "esquecer":
            for campo in args.campos or list(dados):
                dados.pop(campo, None)
            salvar(dados)
    except (OSError, ValueError) as erro:
        sys.exit(f"Não consegui usar as preferências: {erro}")
    for campo, valor in dados.items():
        print(f"{campo}: {valor}")
    if not dados:
        print("Nenhuma preferência guardada.")


if __name__ == "__main__":
    main()
