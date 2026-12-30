"""The person's preferences, to avoid asking the same things for every video."""
import argparse
import json
import sys
from pathlib import Path

# Fica na pasta da pessoa, fora da skill e fora do repositório.
CAMINHO = Path.home() / ".storyvoz" / "preferences.json"
CAMPOS = {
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
OPCOES = {
    "tool": ("libra", "gemini", "voicestudio", "elevenlabs"),
    "language": ("pt", "en", "es", "fr", "it"),
    "pace": ("slow", "normal", "fast"),
    "commercial": ("yes", "no"),
}
# Como as escolhas eram guardadas até dezembro de 2026.
ANTIGAS = {"ferramenta": "tool", "voz": "voice", "idioma": "language", "plataforma": "platform",
           "duracao": "duration", "tom": "tone", "ritmo": "pace", "publico": "audience",
           "comercial": "commercial", "lento": "slow", "rapido": "fast", "sim": "yes", "não": "no",
           "feminina-jovem": "young-female", "feminina-aguda": "bright-female",
           "masculina-jovem": "young-male", "masculina-adulta": "adult-male"}


def carregar(caminho=CAMINHO):
    antigo = Path(caminho).with_name("preferencias.json")
    if antigo.exists() and not Path(caminho).exists():
        return {ANTIGAS.get(campo, campo): ANTIGAS.get(valor, valor)
                for campo, valor in carregar(antigo).items()}
    try:
        dados = json.loads(Path(caminho).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}
    if not isinstance(dados, dict):
        raise ValueError("the file must be a JSON object")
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
        raise ValueError(f'"{item}" is not valid. Use field=value, with one of these fields: '
                         + ", ".join(CAMPOS))
    if campo in OPCOES:
        valor = valor.lower()
        if valor not in OPCOES[campo]:
            raise ValueError(f"{campo} accepts: {CAMPOS[campo]}")
    if campo == "duration" and not (valor.isdecimal() and int(valor) > 0):
        raise ValueError("duration must be a number of seconds")
    return campo, valor


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    acoes = parser.add_subparsers(dest="action", required=True)
    acoes.add_parser("show")
    guardar = acoes.add_parser("save", help="fields: " + ", ".join(CAMPOS))
    guardar.add_argument("items", nargs="+", metavar="field=value")
    esquecer = acoes.add_parser("forget", help="deletes the given fields, or everything")
    esquecer.add_argument("fields", nargs="*")
    args = parser.parse_args()

    try:
        dados = carregar()
        if args.action == "save":
            dados.update(interpretar(item) for item in args.items)
            salvar(dados)
        elif args.action == "forget":
            for campo in args.fields or list(dados):
                dados.pop(campo, None)
            salvar(dados)
    except (OSError, ValueError) as erro:
        sys.exit(f"Could not use the preferences: {erro}")
    for campo, valor in dados.items():
        print(f"{campo}: {valor}")
    if not dados:
        print("No preferences saved.")


if __name__ == "__main__":
    main()
