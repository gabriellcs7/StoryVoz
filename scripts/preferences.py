"""Preferências da pessoa, para não perguntar o mesmo a cada vídeo."""
import argparse
import json
import sys
from pathlib import Path

from lingua import tr

# Fica na pasta da pessoa, fora da skill e fora do repositório.
CAMINHO = Path.home() / ".storyvoz" / "preferencias.json"
CAMPOS = {
    "ferramenta": tr("libra, gemini, voicestudio ou elevenlabs"),
    "voz": tr("young-female, omar, Puck, nome do perfil ou ID da voz"),
    "idioma": tr("pt, en, es, fr ou it"),
    "plataforma": tr("por exemplo, Reels"),
    "duracao": tr("em segundos"),
    "tom": tr("por exemplo, animado"),
    "ritmo": tr("lento, normal ou rapido"),
    "publico": tr("para quem são os vídeos"),
    "comercial": tr("sim ou não"),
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
        raise ValueError(tr("o arquivo deve ser um objeto JSON"))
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
        raise ValueError(tr('"{item}" não serve. Use campo=valor, com um destes campos: ',
                            item=item)
                         + ", ".join(CAMPOS))
    if campo in OPCOES:
        valor = {"nao": "não", "rápido": "rapido"}.get(valor.lower(), valor.lower())
        if valor not in OPCOES[campo]:
            raise ValueError(tr("{campo} aceita: {valores}", campo=campo, valores=CAMPOS[campo]))
    if campo == "duracao" and not (valor.isdecimal() and int(valor) > 0):
        raise ValueError(tr("duracao deve ser um número de segundos"))
    return campo, valor


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    acoes = parser.add_subparsers(dest="action", required=True)
    acoes.add_parser("mostrar")
    guardar = acoes.add_parser("guardar", help=tr("campos: ") + ", ".join(CAMPOS))
    guardar.add_argument("items", nargs="+", metavar="field=value")
    esquecer = acoes.add_parser("esquecer", help=tr("apaga os campos informados, ou tudo"))
    esquecer.add_argument("fields", nargs="*")
    args = parser.parse_args()

    try:
        dados = carregar()
        if args.action == "guardar":
            dados.update(interpretar(item) for item in args.items)
            salvar(dados)
        elif args.action == "esquecer":
            for campo in args.fields or list(dados):
                dados.pop(campo, None)
            salvar(dados)
    except (OSError, ValueError) as erro:
        sys.exit(tr("Não consegui usar as preferências: {erro}", erro=erro))
    for campo, valor in dados.items():
        print(f"{campo}: {valor}")
    if not dados:
        print(tr("Nenhuma preferência guardada."))


if __name__ == "__main__":
    main()
