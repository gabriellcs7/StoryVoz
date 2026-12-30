"""Põe uma narração já gravada em um vídeo pronto, cada fala no tempo da cena.

O roteiro traz o tempo no começo de cada linha, como: [0:03] Olá. A imagem é copiada
sem perder qualidade, e o som original fica mais baixo enquanto a voz fala.
"""
import argparse
import array
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import frases_guardadas
import gerar_legendas
import roteiro
import sincronizar
import volume
from narrar_conferido import nivelar
from lingua import tr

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
        raise ValueError(tr("o arquivo não tem imagem"))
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
            raise ValueError(tr("os trechos têm taxas diferentes"))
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
        partes = gerar_legendas.dividir(frase, max_palavras)
        for bloco, (a, b) in zip(partes, sincronizar.tempos(partes, *sincronizar.analisar(arquivo))):
            blocos.append(bloco)
            intervalos.append((tempo + a, tempo + b))
    return gerar_legendas.srt_por_tempos(blocos, intervalos)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    parser.add_argument("video")
    parser.add_argument("roteiro", help=tr("texto com o tempo de cada fala: [0:03] Olá."))
    parser.add_argument("narracao",
                        help=tr("narração feita com esse roteiro no narrar_conferido.py"))
    parser.add_argument("--saida", required=True, help=tr("vídeo novo; o original não muda"))
    parser.add_argument("--sem-som-original", action="store_true", help=tr("deixa só a voz"))
    parser.add_argument("--legendas", metavar="ARQUIVO", help=tr("salva também as legendas .srt"))
    args = parser.parse_args()
    if Path(args.saida).suffix.lower() not in FORMATOS:
        parser.error(tr("--saida deve terminar em ") + ", ".join(FORMATOS))
    if not Path(args.video).is_file():
        sys.exit(tr("Não encontrei o vídeo."))
    for caminho in filter(None, (args.saida, args.legendas)):
        if Path(caminho).exists():
            sys.exit(tr("{caminho} já existe. Escolha outro nome.", caminho=caminho))

    texto, tempos = roteiro.ler_com_tempos(args.roteiro)
    if not tempos:
        sys.exit(tr("O roteiro precisa do tempo de cada fala no começo da linha, como: [0:03] "
                    "Olá."))
    frases = texto.splitlines()
    try:
        pasta, dados = frases_guardadas.abrir(args.narracao)
    except (OSError, ValueError):
        sys.exit(tr("Não encontrei as frases guardadas dessa narração."))
    guardadas = [f for _, f in sorted(dados["frases"].items(), key=lambda par: int(par[0]))]
    if [f["frase"] for f in guardadas] != frases:
        sys.exit(tr("O texto do roteiro mudou depois da narração. Grave de novo com "
                    "narrar_conferido.py --aproveitar. Mudar só os tempos não precisa disso."))
    arquivos = [pasta / f["versoes"][f["escolhida"] - 1]["arquivo"] for f in guardadas]

    try:
        total, tem_som = examinar(args.video)
        duracoes = [duracao_wav(arquivo) for arquivo in arquivos]
        sobras = achar_sobras(tempos, duracoes, total)
        if sobras:
            print(tr("O vídeo não foi criado, porque estas falas não cabem na cena:"))
            for numero, passa, cena in sobras:
                print(tr("{numero}. passa {passa:.1f}s: {frase}", numero=numero, passa=passa,
                         frase=frases[numero - 1]))
                cabem = [f"{numero}:{v}" for v, versao in enumerate(guardadas[numero - 1]["versoes"], 1)
                         if duracao_wav(pasta / versao["arquivo"]) <= cena]
                if cabem:
                    print(tr("   cabe com --escolher {v1} no narrar_conferido.py", v1=cabem[0]))
            sys.exit(tr("Encurte essas frases, mude os tempos ou grave com --ritmo rapido."))
        intervalos = [(t, t + d) for t, d in zip(tempos, duracoes)]
        with tempfile.TemporaryDirectory() as temporaria:
            bruta, voz, mistura, final = (Path(temporaria, f"{nome}.wav")
                                          for nome in ("bruta", "voz", "mistura", "final"))
            montar_trilha(arquivos, tempos, total, bruta)
            volume.ajustar(bruta, voz)
            if tem_som and not args.sem_som_original:
                misturar(args.video, voz, intervalos, mistura)
                volume.ajustar(mistura, final)
            else:
                final = voz
            gravar_video(args.video, final, args.saida)
        if args.legendas:
            Path(args.legendas).write_text(legendar(frases, arquivos, tempos), encoding="utf-8")
            print(tr("Legendas salvas em {legendas}", legendas=args.legendas))
    except FileNotFoundError:
        sys.exit(tr("Não encontrei o ffmpeg."))
    except (OSError, ValueError, subprocess.CalledProcessError) as erro:
        sys.exit(tr("Não consegui montar o vídeo: {erro}", erro=erro))
    print(tr("Vídeo narrado salvo em {saida}", saida=args.saida))


if __name__ == "__main__":
    main()
