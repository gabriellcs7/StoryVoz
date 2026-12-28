"""Estima a duração da narração de um roteiro."""
import argparse
import sys

import roteiro

# Palavras por minuto: valores aproximados, variam conforme a voz.
RITMOS = {"lento": 130, "normal": 150, "rapido": 170}


def estimar(texto, ritmo="normal"):
    palavras = len(texto.split())
    segundos = round(palavras * 60 / RITMOS[ritmo])
    return palavras, segundos


def ajuste_para_meta(palavras, meta, ritmo="normal"):
    """Palavras a acrescentar (positivo) ou cortar (negativo)."""
    return round(meta * RITMOS[ritmo] / 60) - palavras


def contar(quantidade, nome="palavra"):
    return f"{quantidade} {nome}" + ("" if quantidade == 1 else "s")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", help="arquivo de texto com o roteiro (UTF-8)")
    parser.add_argument("--ritmo", choices=RITMOS, default="normal")
    parser.add_argument("--meta", type=int, help="duração desejada em segundos")
    args = parser.parse_args()
    if args.meta is not None and args.meta <= 0:
        parser.error("--meta deve ser maior que zero")

    palavras, segundos = estimar(roteiro.ler(args.arquivo), args.ritmo)
    print(f"{contar(palavras)}, cerca de {contar(segundos, 'segundo')} ({args.ritmo})")
    if args.meta is not None:
        ajuste = ajuste_para_meta(palavras, args.meta, args.ritmo)
        if ajuste > 0:
            print(f"Para {contar(args.meta, 'segundo')}, acrescente cerca de {contar(ajuste)}.")
        elif ajuste < 0:
            print(f"Para {contar(args.meta, 'segundo')}, corte cerca de {contar(-ajuste)}.")
        else:
            print(f"O roteiro já está na meta de {contar(args.meta, 'segundo')}.")


if __name__ == "__main__":
    main()
