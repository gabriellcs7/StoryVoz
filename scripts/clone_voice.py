"""Creates a Voice Studio profile from a voice recording."""
import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

import voicestudio

PERFIS_URL = f"{voicestudio.BASE}/profiles"
IDIOMAS = {"pt": "Portuguese", "en": "English", "es": "Spanish",
           "fr": "French", "it": "Italian"}
EXTENSOES = {".wav", ".mp3", ".m4a", ".flac", ".ogg"}
TEXTO_LEITURA = (
    "Oi, esta é a minha voz de verdade. Gosto de falar com calma e clareza. "
    "Hoje quero contar uma novidade: preparei um roteiro curto para o meu vídeo. "
    "Repare no ritmo, respire fundo e vamos gravar. "
    "Que bom ter você aqui até o final!"
)
READING_TEXT = (
    "Hi, this is my real voice. I like to speak calmly and clearly. "
    "Today I have some news: I wrote a short script for my video. "
    "Notice the rhythm, take a deep breath, and let's record. "
    "It's great to have you here until the end!"
)

TEXTOS = {"pt": TEXTO_LEITURA, "en": READING_TEXT}


def duracao(caminho):
    """Segundos da gravação, ou None quando não dá para medir."""
    if caminho.suffix.lower() == ".wav":
        try:
            with wave.open(str(caminho)) as audio:
                return audio.getnframes() / audio.getframerate()
        except (wave.Error, EOFError):
            pass
    try:    # m4a do Gravador de Som, mp3 e outros: só com o ffprobe instalado
        saida = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(caminho)], capture_output=True, text=True, check=True)
        return float(saida.stdout)
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None


def problema_na_gravacao(caminho):
    """Devolve o que impede o uso da gravação, ou None."""
    caminho = Path(caminho)
    if not caminho.is_file():
        return "Recording not found."
    if caminho.suffix.lower() not in EXTENSOES:
        return "Use a wav, mp3, m4a, flac or ogg file."
    segundos = duracao(caminho)
    if segundos is not None and not 5 <= segundos <= 20:
        return f"The recording is {segundos:.0f}s long; record 10 to 20 seconds."
    return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", help="10 to 20 seconds of audio with only the voice")
    parser.add_argument("--name", default="My Voice")
    parser.add_argument("--text", default=None,
                        help="what is said in the recording (default: the text in the guide)")
    parser.add_argument("--language", choices=IDIOMAS, default="pt")
    parser.add_argument("--authorized", action="store_true",
                        help="confirms that the voice is yours or that its owner authorized it")
    voicestudio.adicionar_confirmacao(parser)
    args = parser.parse_args()
    voicestudio.exigir_confirmacao(args.confirm)

    if not args.authorized:
        sys.exit("Cloning requires authorization. Confirm whose voice it is and use --authorized.")
    problema = problema_na_gravacao(args.recording)
    if problema:
        sys.exit(problema)

    try:
        with urllib.request.urlopen(PERFIS_URL, timeout=30) as resposta:
            nomes = {perfil["name"].lower() for perfil in json.load(resposta)}
        if args.name.lower() in nomes:
            sys.exit(f'A profile named "{args.name}" already exists. Choose another name with '
                     '--name.')
        corpo, cabecalhos = voicestudio.montar_formulario(
            {"name": args.name, "ref_text": args.text or TEXTOS.get(args.language, TEXTO_LEITURA),
             "language": IDIOMAS[args.language]},
            Path(args.recording),
        )
        pedido = urllib.request.Request(PERFIS_URL, corpo, cabecalhos, method="POST")
        with urllib.request.urlopen(pedido, timeout=300) as resposta:
            resposta.read()
    except urllib.error.HTTPError as erro:
        sys.exit(f"Voice Studio refused the recording (HTTP {erro.code}).")
    except OSError:
        sys.exit(voicestudio.SEM_RESPOSTA)

    print(f'Profile "{args.name}" created. Use --voice "{args.name}" in narrate.py.')


if __name__ == "__main__":
    main()
