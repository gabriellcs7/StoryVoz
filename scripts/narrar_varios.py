"""Narra vários roteiros seguidos, na Libra ou no Voice Studio, um áudio conferido para cada."""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

import frases_guardadas
import libra
import narrar_conferido
import roteiro
import voicestudio
from lingua import tr


def listar_roteiros(caminhos):
    """Aceita arquivos e pastas; de uma pasta, usa os .txt em ordem de nome."""
    roteiros = []
    for caminho in map(Path, caminhos):
        roteiros += sorted(caminho.glob("*.txt")) if caminho.is_dir() else [caminho]
    nomes = [r.stem.lower() for r in roteiros]
    repetidos = {nome for nome in nomes if nomes.count(nome) > 1}
    if repetidos:
        raise ValueError(tr("há roteiros com o mesmo nome: {v1}", v1=', '.join(sorted(repetidos))))
    if not roteiros:
        raise ValueError(tr("não encontrei nenhum roteiro .txt"))
    return roteiros


def separar_parcial(saida):
    """Se a narração parou no meio, devolve a pasta com as frases que já ficaram prontas."""
    frases = frases_guardadas.pasta_de(saida)
    parcial = saida.with_name(f"{saida.stem}-parcial")
    if (frases / frases_guardadas.INDICE).is_file():
        # A pasta nova já traz tudo o que havia na parcial anterior.
        if (parcial / frases_guardadas.INDICE).is_file():
            shutil.rmtree(parcial)
        frases.rename(parcial)
    return parcial if (parcial / frases_guardadas.INDICE).is_file() else None


def opcoes_de_voz(args):
    opcoes = ["--voz", args.voz, "--tentativas", str(args.tentativas)]
    for nome in ("padrao", "libra", "idioma", "ritmo", "amostra", "texto_amostra"):
        if getattr(args, nome):
            opcoes += ["--" + nome.replace("_", "-"), getattr(args, nome)]
    return opcoes


def montar_comando(arquivo, saida, args, parcial):
    comando = [sys.executable, narrar_conferido.__file__, str(arquivo), "--saida", str(saida)]
    if args.confirmar:
        comando.append("--confirmar")
    if args.rapido:
        comando.append("--rapido")
    # Ao continuar, a voz vem das frases que já estavam prontas.
    return comando + (["--aproveitar", str(parcial)] if parcial else opcoes_de_voz(args))


def em_minutos(segundos):
    return f"{max(1, round(segundos / 60))} min"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    parser.add_argument("roteiros", nargs="+", help=tr("arquivos .txt, ou uma pasta com eles"))
    parser.add_argument("--pasta", required=True, help=tr("onde salvar as narrações"))
    narrar_conferido.adicionar_opcoes_de_gravacao(parser)
    voicestudio.adicionar_confirmacao(parser)
    args = parser.parse_args()
    narrar_conferido.conferir_amostra(parser, args)
    if not args.libra:
        voicestudio.exigir_confirmacao(args.confirmar)
    elif libra.faltando():
        sys.exit(libra.FALTA)
    try:
        roteiros = listar_roteiros(args.roteiros)
    except ValueError as erro:
        sys.exit(tr("Não dá para começar: {erro}.", erro=erro))
    # Lê todos antes, para um arquivo com problema não aparecer só no fim da fila.
    tamanhos = {arquivo: len(roteiro.ler(arquivo)) for arquivo in roteiros}
    pasta = Path(args.pasta)
    pasta.mkdir(parents=True, exist_ok=True)

    prontas, falhas, gasto, lidos = [], [], 0, 0
    for vez, arquivo in enumerate(roteiros, 1):
        saida = pasta / f"{arquivo.stem}.mp3"
        print(tr("\n[{vez} de {total}] {nome}", vez=vez, total=len(roteiros), nome=arquivo.name),
              flush=True)
        if saida.exists():
            print(tr("Já estava pronta."), flush=True)
            prontas.append(tr("{name}: já estava pronta", name=saida.name))
            continue
        if not args.libra and not voicestudio.esta_aberto():
            sys.exit(tr("{sem_resposta}\nO que ficou pronto está guardado: rode o mesmo comando "
                        "para continuar.", sem_resposta=voicestudio.SEM_RESPOSTA))
        inicio = time.monotonic()
        parcial = separar_parcial(saida)
        codigo = subprocess.run(montar_comando(arquivo, saida, args, parcial)).returncode
        if not saida.exists():
            falhas.append(arquivo.name)
            continue
        if parcial:
            shutil.rmtree(parcial)
        prontas.append(saida.name + (tr(": tem frases para CONFERIR") if codigo else ": ok"))
        gasto += time.monotonic() - inicio
        lidos += tamanhos[arquivo]
        faltam = sum(tamanhos[r] for r in roteiros[vez:] if not (pasta / f"{r.stem}.mp3").exists())
        if faltam:
            print(tr("Faltam cerca de {v1}.", v1=em_minutos(gasto / lidos * faltam)), flush=True)

    print(tr("\nResumo"))
    for linha in prontas + [nome + tr(": falhou") for nome in falhas]:
        print(f"- {linha}")
    if falhas:
        sys.exit(tr("Rode o mesmo comando para tentar de novo só o que falta."))


if __name__ == "__main__":
    main()
