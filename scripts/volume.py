"""Deixa uma narração no volume usado como referência nas redes (-14 LUFS)."""
import argparse
import json
import os
import re
import subprocess
import sys

from lingua import tr

ALVO = -14.0
REFORCO_MAXIMO = 3.0    # dB além do ganho simples; mais que isso achata a voz


def ler_medidas(saida):
    """Lê o bloco JSON que o filtro loudnorm do ffmpeg escreve no fim."""
    blocos = re.findall(r"\{[^{}]*\}", saida)
    if not blocos:
        raise ValueError(tr("o ffmpeg não devolveu as medidas de volume"))
    volume = float(json.loads(blocos[-1])["input_i"])
    if volume == float("-inf"):
        raise ValueError(tr("o áudio está mudo"))
    return volume


def montar_filtro(ganho):
    """Aumenta o volume e segura só os picos, para não estourar."""
    return (f"volume={ganho:.2f}dB,aresample=192000,"
            "alimiter=limit=0.84:level=disabled,aresample=44100")


def medir(entrada, filtro="anull"):
    """Volume em LUFS que o áudio tem, ou teria depois do filtro."""
    saida = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(entrada),
         "-af", f"{filtro},loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, encoding="utf-8", errors="replace", check=True)
    return ler_medidas(saida.stderr)


def ajustar(entrada, saida):
    """Leva o áudio ao alvo. Devolve o volume de antes e o de depois, em LUFS."""
    antes = medir(entrada)
    ganho = simples = ALVO - antes
    depois = medir(entrada, montar_filtro(ganho))
    for _ in range(2):    # segurar os picos tira um pouco do volume; compensa
        if abs(ALVO - depois) < 0.3:
            break
        ganho = min(ganho + ALVO - depois, simples + REFORCO_MAXIMO)
        depois = medir(entrada, montar_filtro(ganho))
    qualidade = [] if str(saida).lower().endswith(".wav") else ["-b:a", "192k"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(entrada),
                    "-af", montar_filtro(ganho), *qualidade, str(saida)], check=True)
    return antes, depois


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    parser.add_argument("audio")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not os.path.isfile(args.audio):
        sys.exit(tr("Não encontrei o áudio."))
    if os.path.exists(args.output):
        sys.exit(tr("{saida} já existe. Escolha outro nome em --output.", saida=args.output))
    try:
        antes, depois = ajustar(args.audio, args.output)
    except FileNotFoundError:
        sys.exit(tr("Não encontrei o ffmpeg."))
    except (subprocess.CalledProcessError, ValueError) as erro:
        sys.exit(tr("Não consegui ajustar o volume: {erro}", erro=erro))
    print(tr("Volume ajustado de {antes:.1f} para {depois:.1f} LUFS em {saida}", antes=antes,
             depois=depois, saida=args.output))


if __name__ == "__main__":
    main()
