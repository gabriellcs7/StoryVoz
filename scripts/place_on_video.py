"""Puts an existing narration on a finished video, each line at the time of its scene.

The script has the time at the start of each line, like: [0:03] Hello. The picture is
copied without quality loss, and the original sound gets lower while the voice speaks.
"""
import argparse
import array
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import saved_phrases
import generate_captions
import script
import sync
import volume
from narrate import nivelar

REDUCAO = 12    # dB a menos no som original durante a fala
RAMPA = 0.25    # segundos para baixar e para voltar
FORMATOS = (".mp4", ".mov", ".mkv")


def ler_wav(arquivo):
    with wave.open(str(arquivo)) as audio:
        return array.array("h", audio.readframes(audio.getnframes())), audio.getframerate()


def duracao_wav(arquivo):
    with wave.open(str(arquivo)) as audio:
        return audio.getnframes() / audio.getframerate()


def examinar(video):
    """Devolve a duração, em segundos, e se o vídeo tem som."""
    saida = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
         "-of", "default=nw=1", str(video)],
        capture_output=True, encoding="utf-8", errors="replace", check=True).stdout
    dados = saida.split()
    if "codec_type=video" not in dados:
        raise ValueError("the file has no picture")
    duracao = [d.partition("=")[2] for d in dados if d.startswith("duration=")]
    return float(duracao[0]), "codec_type=audio" in dados


def achar_sobras(tempos, duracoes, total):
    """Falas que não cabem: (número, segundos que passam, segundos da cena)."""
    sobras = []
    for numero, (inicio, fim, fala) in enumerate(
            zip(tempos, tempos[1:] + [total], duracoes), 1):
        if fala > fim - inicio:
            sobras.append((numero, fala - (fim - inicio), max(0.0, fim - inicio)))
    return sobras


def montar_trilha(arquivos, tempos, total, destino):
    """Um áudio do tamanho do vídeo, com cada fala no seu tempo."""
    trilha = taxa = None
    for arquivo, tempo in zip(arquivos, tempos):
        fala, taxa_da_fala = ler_wav(arquivo)
        if trilha is None:
            taxa = taxa_da_fala
            trilha = array.array("h", bytes(2 * round(total * taxa)))
        if taxa_da_fala != taxa:
            raise ValueError("the clips have different sample rates")
        inicio = round(tempo * taxa)
        fala = nivelar(fala)[:len(trilha) - inicio]
        trilha[inicio:inicio + len(fala)] = fala
    with wave.open(str(destino), "wb") as audio:
        audio.setparams((1, 2, taxa, 0, "NONE", ""))
        audio.writeframes(trilha.tobytes())


def filtro_do_original(intervalos):
    """Baixa o som original durante as falas, com uma rampa nas pontas."""
    falando = "+".join(f"clip(min((t-{a:.2f})/{RAMPA}+1,({b:.2f}-t)/{RAMPA}+1),0,1)"
                       for a, b in intervalos)
    return f"volume='pow(10,-{REDUCAO}/20*min(1,{falando}))':eval=frame"


def misturar(video, voz, intervalos, destino):
    comum = "aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(voz), "-i", str(video), "-filter_complex",
         f"[0:a]{comum}[v];[1:a:0]{comum},{filtro_do_original(intervalos)}[o];"
         "[v][o]amix=inputs=2:duration=first:normalize=0[m]",
         "-map", "[m]", "-c:a", "pcm_f32le", str(destino)], check=True)


def gravar_video(video, audio, destino):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-n", "-i", str(video), "-i", str(audio), "-map", "0:v:0",
         "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", str(destino)], check=True)


def legendar(frases, arquivos, tempos, max_palavras=6):
    blocos, intervalos = [], []
    for frase, arquivo, tempo in zip(frases, arquivos, tempos):
        partes = generate_captions.dividir(frase, max_palavras)
        for bloco, (a, b) in zip(partes, sync.tempos(partes, *sync.analisar(arquivo))):
            blocos.append(bloco)
            intervalos.append((tempo + a, tempo + b))
    return generate_captions.srt_por_tempos(blocos, intervalos)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("script", help="text with the time of each line: [0:03] Hello.")
    parser.add_argument("narration",
                        help="narration made from this script with narrate.py")
    parser.add_argument("--output", required=True, help="new video; the original is not changed")
    parser.add_argument("--mute-original", action="store_true", help="keeps only the voice")
    parser.add_argument("--captions", metavar="FILE", help="also saves .srt captions")
    args = parser.parse_args()
    if Path(args.output).suffix.lower() not in FORMATOS:
        parser.error("--output must end in " + ", ".join(FORMATOS))
    if not Path(args.video).is_file():
        sys.exit("Video not found.")
    for caminho in filter(None, (args.output, args.captions)):
        if Path(caminho).exists():
            sys.exit(f"{caminho} already exists. Choose another name.")

    texto, tempos = script.ler_com_tempos(args.script)
    if not tempos:
        sys.exit("Each line of the script needs its time at the start, like: [0:03] Hello.")
    frases = texto.splitlines()
    try:
        pasta, dados = saved_phrases.abrir(args.narration)
    except (OSError, ValueError):
        sys.exit("The saved phrases for this narration were not found.")
    guardadas = [f for _, f in sorted(dados["frases"].items(), key=lambda par: int(par[0]))]
    if [f["frase"] for f in guardadas] != frases:
        sys.exit("The script text changed after the narration. Record again with narrate.py "
                 "--reuse. Changing only the times doesn't require this.")
    arquivos = [pasta / f["versoes"][f["escolhida"] - 1]["arquivo"] for f in guardadas]

    try:
        total, tem_som = examinar(args.video)
        duracoes = [duracao_wav(arquivo) for arquivo in arquivos]
        sobras = achar_sobras(tempos, duracoes, total)
        if sobras:
            print("The video was not created, because these lines don't fit their scenes:")
            for numero, passa, cena in sobras:
                print(f"{numero}. {passa:.1f}s too long: {frases[numero - 1]}")
                cabem = [f"{numero}:{v}" for v, versao in enumerate(guardadas[numero - 1]["versoes"], 1)
                         if duracao_wav(pasta / versao["arquivo"]) <= cena]
                if cabem:
                    print(f"   fits with --choose {cabem[0]} in narrate.py")
            sys.exit("Shorten these lines, change the times or record with --pace fast.")
        intervalos = [(t, t + d) for t, d in zip(tempos, duracoes)]
        with tempfile.TemporaryDirectory() as temporaria:
            bruta, voz, mistura, final = (Path(temporaria, f"{nome}.wav")
                                          for nome in ("bruta", "voz", "mistura", "final"))
            montar_trilha(arquivos, tempos, total, bruta)
            volume.ajustar(bruta, voz)
            if tem_som and not args.mute_original:
                misturar(args.video, voz, intervalos, mistura)
                volume.ajustar(mistura, final)
            else:
                final = voz
            gravar_video(args.video, final, args.output)
        if args.captions:
            Path(args.captions).write_text(legendar(frases, arquivos, tempos), encoding="utf-8")
            print(f"Captions saved to {args.captions}")
    except FileNotFoundError:
        sys.exit("ffmpeg not found.")
    except (OSError, ValueError, subprocess.CalledProcessError) as erro:
        sys.exit(f"Could not build the video: {erro}")
    print(f"Narrated video saved to {args.output}")


if __name__ == "__main__":
    main()
