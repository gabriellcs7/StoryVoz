"""Dicionário de pronúncia: como falar nomes, siglas e palavras difíceis."""
import argparse
import json
import re
import sys
from pathlib import Path

from lingua import tr

# Fica na pasta da pessoa, fora da skill e fora do repositório.
CAMINHO = Path.home() / ".storyvoz" / "pronuncia.json"
# Em português, várias vozes da Libra dizem "skill" como "que eu"; assim, todas acertam.
LIBRA = {"skill": "isquíl", "skills": "isquíls"}


def carregar(caminho=CAMINHO):
    try:
        with open(caminho, encoding="utf-8-sig") as arquivo:
            dados = json.load(arquivo)
    except FileNotFoundError:
        return {}
    if not isinstance(dados, dict):
        raise ValueError(tr("o dicionário deve ser um objeto JSON"))
    return dados


def para_libra(dicionario, idioma):
    """Soma as correções da Libra; o que a pessoa ensinou vale mais."""
    if idioma != "pt":
        return dicionario
    ensinadas = {escrita.lower() for escrita in dicionario}
    return {**{e: fala for e, fala in LIBRA.items() if e not in ensinadas}, **dicionario}


def salvar(dicionario, caminho=CAMINHO):
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(dicionario, arquivo, ensure_ascii=False, indent=2)


def aplicar(texto, dicionario):
    """Troca palavras inteiras, sem diferenciar maiúsculas, em uma só passada."""
    if not dicionario:
        return texto
    formas = {escrita.lower(): fala for escrita, fala in dicionario.items()}
    # As maiores primeiro, para "Story Voz" valer antes de "Voz".
    opcoes = "|".join(re.escape(e) for e in sorted(formas, key=len, reverse=True))
    padrao = re.compile(rf"(?<!\w)(?:{opcoes})(?!\w)", re.IGNORECASE)
    return padrao.sub(lambda m: formas.get(m.group(0).lower(), m.group(0)), texto)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    acoes = parser.add_subparsers(dest="action", required=True)
    adicionar = acoes.add_parser("adicionar", help=tr("ensina uma pronúncia"))
    adicionar.add_argument("written")
    adicionar.add_argument("spoken")
    remover = acoes.add_parser("remover")
    remover.add_argument("written")
    acoes.add_parser("listar")
    args = parser.parse_args()

    dicionario = carregar()
    if args.action == "listar":
        for escrita, fala in dicionario.items():
            print(f"{escrita} -> {fala}")
        if not dicionario:
            print(tr("O dicionário está vazio."))
        return
    escrita = args.written.strip()
    if not escrita:
        sys.exit(tr("Informe a palavra."))
    anterior = [e for e in dicionario if e.lower() == escrita.lower()]
    for e in anterior:
        del dicionario[e]
    if args.action == "adicionar":
        dicionario[escrita] = args.spoken
    elif not anterior:
        sys.exit(tr('"{escrita}" não está no dicionário.', escrita=escrita))
    salvar(dicionario)
    print(tr("Dicionário atualizado."))


if __name__ == "__main__":
    main()
