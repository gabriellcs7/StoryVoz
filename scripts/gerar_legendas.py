"""Gera legendas .srt a partir de um roteiro."""
import argparse
import re
import subprocess
import sys

import roteiro
import sincronizar
from estimar_duracao import RITMOS, estimar
from lingua import tr


def dividir(texto, max_palavras=6):
    """Blocos curtos, sem juntar frases diferentes."""
    blocos = []
    for frase in re.split(r"(?<=[.!?…])\s+", texto.strip()):
        palavras = frase.split()
        if not palavras:
            continue
        # Blocos de tamanho parecido, para não sobrar uma palavra sozinha.
        quantidade = -(-len(palavras) // max_palavras)
        tamanho, sobra = divmod(len(palavras), quantidade)
        inicio = 0
        for i in range(quantidade):
            fim = inicio + tamanho + (1 if i < sobra else 0)
            blocos.append(" ".join(palavras[inicio:fim]))
            inicio = fim
    return blocos


def formatar_tempo(segundos):
    ms = round(segundos * 1000)
    horas, ms = divmod(ms, 3_600_000)
    minutos, ms = divmod(ms, 60_000)
    segundos, ms = divmod(ms, 1000)
    return f"{horas:02}:{minutos:02}:{segundos:02},{ms:03}"


def gerar_srt(texto, duracao, max_palavras=6):
    """Distribui a duração conforme a quantidade de palavras de cada bloco."""
    blocos = dividir(texto, max_palavras)
    total = sum(len(bloco.split()) for bloco in blocos)
    partes, anteriores = [], 0
    for numero, bloco in enumerate(blocos, 1):
        inicio = duracao * anteriores / total
        anteriores += len(bloco.split())
        fim = duracao * anteriores / total
        partes.append(f"{numero}\n{formatar_tempo(inicio)} --> {formatar_tempo(fim)}\n{bloco}\n")
    return "\n".join(partes)


def srt_por_tempos(blocos, intervalos):
    return "\n".join(
        f"{n}\n{formatar_tempo(inicio)} --> {formatar_tempo(fim)}\n{bloco}\n"
        for n, (bloco, (inicio, fim)) in enumerate(zip(blocos, intervalos), 1)
    )


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    parser.add_argument("arquivo", help=tr("roteiro em texto (UTF-8)"))
    parser.add_argument("--duracao", type=float, help=tr("duração do áudio em segundos"))
    parser.add_argument("--audio", help=tr("narração pronta, para sincronizar (usa o ffmpeg)"))
    parser.add_argument("--ritmo", choices=RITMOS, default="normal", help=tr("usado sem --duracao"))
    parser.add_argument("--max-palavras", type=int, default=6)
    parser.add_argument("--saida", default="legendas.srt")
    args = parser.parse_args()
    if args.max_palavras < 1 or (args.duracao is not None and args.duracao <= 0):
        parser.error(tr("--max-palavras e --duracao devem ser maiores que zero"))

    texto = roteiro.ler(args.arquivo)
    if args.audio:
        try:
            duracao, pausas = sincronizar.analisar(args.audio)
        except FileNotFoundError:
            sys.exit(tr("Não encontrei o ffmpeg. Instale-o ou use --duracao."))
        except (subprocess.CalledProcessError, ValueError):
            sys.exit(tr("Não consegui ler o áudio."))
        blocos = dividir(texto, args.max_palavras)
        intervalos = sincronizar.tempos(blocos, duracao, pausas)
        if not intervalos:
            sys.exit(tr("Não encontrei fala no áudio."))
        with open(args.saida, "w", encoding="utf-8") as arquivo:
            arquivo.write(srt_por_tempos(blocos, intervalos))
        print(tr("Legendas sincronizadas salvas em {saida}", saida=args.saida))
        return
    duracao = args.duracao or estimar(texto, args.ritmo)[1] or 1
    with open(args.saida, "w", encoding="utf-8") as arquivo:
        arquivo.write(gerar_srt(texto, duracao, args.max_palavras))
    print(tr("Legendas salvas em {saida}", saida=args.saida))


if __name__ == "__main__":
    main()
