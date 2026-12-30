"""Estimates how long the narration of a script will take."""
import argparse
import re
import sys

import check
import script

# Palavras por minuto: valores aproximados, variam conforme a voz.
RITMOS = {"slow": 130, "normal": 150, "fast": 170}


def estimar(texto, ritmo="normal"):
    palavras = len(texto.split())
    segundos = round(palavras * 60 / RITMOS[ritmo])
    return palavras, segundos


def ajuste_para_meta(palavras, meta, ritmo="normal"):
    """Palavras a acrescentar (positivo) ou cortar (negativo)."""
    return round(meta * RITMOS[ritmo] / 60) - palavras


def estimar_fala(frase, ritmo="normal", idioma="pt"):
    """Segundos de uma frase curta, em que contar palavras erra mais."""
    pausas = len(re.findall(r"[,;:.!?…](?=\s)", frase))
    segundos = check.silabas(frase, idioma) / 5.2 + 0.15 * pausas
    return segundos * RITMOS["normal"] / RITMOS[ritmo]


def contar(quantidade, nome="word"):
    return f"{quantidade} {nome}" + ("" if quantidade == 1 else "s")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="text file with the script (UTF-8)")
    parser.add_argument("--pace", choices=RITMOS, default="normal")
    parser.add_argument("--target", type=int, help="desired duration in seconds")
    args = parser.parse_args()
    if args.target is not None and args.target <= 0:
        parser.error("--target must be greater than zero")

    texto, tempos = script.ler_com_tempos(args.file)
    if tempos:
        for numero, (frase, inicio, fim) in enumerate(
                zip(texto.splitlines(), tempos, tempos[1:] + [None]), 1):
            fala = estimar_fala(frase, args.pace)
            cabe = ("until the end of the video" if fim is None
                    else f"{fim - inicio:.1f}s available")
            aviso = "  TOO LONG" if fim is not None and fala > fim - inicio else ""
            print(f"{numero}. speech takes about {fala:.1f}s, {cabe}" + aviso)
        return
    palavras, segundos = estimar(texto, args.pace)
    print(f"{contar(palavras)}, about {contar(segundos, 'second')} ({args.pace})")
    if args.target is not None:
        ajuste = ajuste_para_meta(palavras, args.target, args.pace)
        if ajuste > 0:
            print(f"For {contar(args.target, 'second')}, add about {contar(ajuste)}.")
        elif ajuste < 0:
            print(f"For {contar(args.target, 'second')}, cut about {contar(-ajuste)}.")
        else:
            print(f"The script already meets the target of {contar(args.target, 'second')}.")


if __name__ == "__main__":
    main()
