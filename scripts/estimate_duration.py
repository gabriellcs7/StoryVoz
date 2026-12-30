"""Estima a duração da narração de um roteiro."""
import argparse
import re
import sys

import check
import script
from lingua import tr

# Palavras por minuto: valores aproximados, variam conforme a voz.
RITMOS = {"lento": 130, "normal": 150, "rapido": 170}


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


def contar(quantidade, nome="palavra"):
    return f"{quantidade} {tr(nome)}" + ("" if quantidade == 1 else "s")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    parser.add_argument("file", help=tr("arquivo de texto com o roteiro (UTF-8)"))
    parser.add_argument("--pace", choices=RITMOS, default="normal")
    parser.add_argument("--target", type=int, help=tr("duração desejada em segundos"))
    args = parser.parse_args()
    if args.target is not None and args.target <= 0:
        parser.error(tr("--target deve ser maior que zero"))

    texto, tempos = script.ler_com_tempos(args.file)
    if tempos:
        for numero, (frase, inicio, fim) in enumerate(
                zip(texto.splitlines(), tempos, tempos[1:] + [None]), 1):
            fala = estimar_fala(frase, args.pace)
            cabe = (tr("até o fim do vídeo") if fim is None
                    else tr("cabem {cena:.1f}s", cena=fim - inicio))
            aviso = tr("  PASSA") if fim is not None and fala > fim - inicio else ""
            print(tr("{numero}. fala cerca de {fala:.1f}s, {cabe}", numero=numero, fala=fala,
                     cabe=cabe) + aviso)
        return
    palavras, segundos = estimar(texto, args.pace)
    print(tr("{v1}, cerca de {v2} ({ritmo})", v1=contar(palavras), v2=contar(segundos, 'segundo'),
             ritmo=args.pace))
    if args.target is not None:
        ajuste = ajuste_para_meta(palavras, args.target, args.pace)
        if ajuste > 0:
            print(tr("Para {v1}, acrescente cerca de {v2}.", v1=contar(args.target, 'segundo'),
                     v2=contar(ajuste)))
        elif ajuste < 0:
            print(tr("Para {v1}, corte cerca de {v2}.", v1=contar(args.target, 'segundo'),
                     v2=contar(-ajuste)))
        else:
            print(tr("O roteiro já está na meta de {v1}.", v1=contar(args.target, 'segundo')))


if __name__ == "__main__":
    main()
