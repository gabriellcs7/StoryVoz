"""Generates the narration as an MP3 with ElevenLabs, Google Gemini or the local Voice Studio."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import gemini
import pronunciation
import script
import voicestudio
import volume

ELEVENLABS = "https://api.elevenlabs.io"
# API local do Voice Studio (formato compatível com a da OpenAI).
VOICESTUDIO = f"{voicestudio.BASE}/v1/audio/speech"
# A que deu as vozes preferidas no teste de escuta em português.
SEMENTE_PADRAO = 2
# No Gemini, 8 mil caracteres dão cerca de 9 minutos, perto do máximo por pedido.
LIMITES = {"elevenlabs": 10000, "gemini": 8000, "voicestudio": 4096}


def montar_pedido(texto, voz, chave=None, ferramenta="elevenlabs",
                  idioma="pt", semente=None, genero="female", descricao=None):
    cabecalhos = {"Content-Type": "application/json"}
    if ferramenta == "elevenlabs":
        url = f"{ELEVENLABS}/v1/text-to-speech/{urllib.parse.quote(voz, safe='')}?output_format=mp3_44100_128"
        corpo = {"text": texto, "model_id": "eleven_multilingual_v2"}
        cabecalhos["xi-api-key"] = chave
    else:
        url = VOICESTUDIO
        # Sem o idioma, o sotaque fica por conta do modelo. 32 passos é o
        # nível de qualidade documentado (o padrão do programa é 16).
        corpo = {"model": "tts-1", "input": texto, "voice": voz,
                 "response_format": "mp3", "language": idioma, "num_step": 32}
        # Só a voz padrão é descrita: um perfil clonado já tem a própria voz.
        if voz == "default":
            corpo["instruct"] = descricao or f"{genero}, young adult, moderate pitch"
            if semente is None:
                semente = SEMENTE_PADRAO
    if semente is not None:
        corpo["seed"] = semente
    return urllib.request.Request(url, json.dumps(corpo).encode(), cabecalhos, method="POST")


def sementes(quantidade, primeira=SEMENTE_PADRAO):
    """A primeira é a preferida; as demais dão outras versões."""
    outras = [n for n in range(1, quantidade + 1) if n != primeira]
    return [primeira] + outras[:quantidade - 1]


def nomes_de_saida(saida, quantidade):
    if quantidade == 1:
        return [saida]
    base, extensao = os.path.splitext(saida)
    return [f"{base}-{n}{extensao}" for n in range(1, quantidade + 1)]


def baixar(pedido):
    with urllib.request.urlopen(pedido, timeout=300) as resposta:
        return resposta.read()


def salvar_do_gemini(resposta, saida):
    """Converte e acerta o volume, sem perder a gravação se a conversão falhar."""
    bruto = Path(saida).with_name(f"{Path(saida).stem}-gemini.wav")
    bruto.write_bytes(gemini.extrair_audio(resposta))
    try:
        volume.ajustar(bruto, saida)
    except (OSError, ValueError, subprocess.CalledProcessError):
        sys.exit(f"Could not convert the audio, but the recording is in {bruto}")
    bruto.unlink()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="script as text (UTF-8)")
    parser.add_argument("--tool", choices=LIMITES, default="elevenlabs")
    parser.add_argument("--voice", default="default",
                        help="ElevenLabs voice_id, Voice Studio profile or Gemini voice: "
                             + ", ".join(gemini.VOZES))
    parser.add_argument("--output", default="narration.mp3")
    parser.add_argument("--language", choices=["pt", "en", "es", "fr", "it"], default="pt",
                        help="script language (used in Voice Studio)")
    parser.add_argument("--description",
                        help=('creates a voice, such as "male, middle-aged, low pitch" (Voice '
                              'Studio only)'))
    parser.add_argument("--style",
                        help='how to speak: "warm and cheerful" (Gemini only)')
    parser.add_argument("--gemini-model", choices=gemini.MODELOS, default="flash")
    parser.add_argument("--no-dictionary", action="store_true",
                        help="does not apply the pronunciation dictionary")
    parser.add_argument("--seed", type=int, help="change the number to generate another version")
    voicestudio.adicionar_confirmacao(
        parser, "authorizes spending ElevenLabs credits, using Gemini or using Voice Studio")
    parser.add_argument("--variations", type=int, choices=range(1, 6), default=1,
                        help="versions to choose from (Voice Studio only)")
    args = parser.parse_args()
    if args.variations > 1 and args.tool != "voicestudio":
        parser.error("--variations is only for Voice Studio, to avoid spending credits or the "
                     "daily limit")

    if args.tool == "voicestudio" and (args.voice == "default") == (not args.description):
        parser.error("in Voice Studio, use --description or --voice; for the voices that come "
                     "with the skill, use narrate.py")

    texto = script.ler(args.file)
    if not args.no_dictionary:
        try:
            texto = pronunciation.aplicar(texto, pronunciation.carregar())
        except (OSError, ValueError) as erro:
            sys.exit(f"Could not read {pronunciation.CAMINHO}: {erro}")
    saidas = nomes_de_saida(args.output, args.variations)
    for saida in saidas:
        if os.path.exists(saida):
            sys.exit(f"{saida} already exists. Choose another name in --output.")
    limite = LIMITES[args.tool]
    if len(texto) > limite:
        sys.exit(f"Script too long: the limit is {limite} characters.")
    chave = None
    if args.tool == "voicestudio":
        voicestudio.exigir_confirmacao(args.confirm)
    else:
        if args.voice == "default":
            sys.exit("Choose the voice with --voice.")
        if args.tool == "gemini":
            if not shutil.which("ffmpeg"):
                sys.exit("ffmpeg not found.")
            if not args.confirm:
                sys.exit(f"{gemini.AVISO}\nIf the person agrees, run it again with --confirm.")
        elif not args.confirm:
            sys.exit(f"This will spend credits ({len(texto)} characters). Run it again with "
                     "--confirm.")
        variavel = gemini.CHAVE if args.tool == "gemini" else "ELEVENLABS_API_KEY"
        chave = os.environ.get(variavel)
        if not chave:
            sys.exit(f"Set the {variavel} environment variable.")

    if args.variations == 1:
        lista = [args.seed]
    else:
        lista = sementes(args.variations, SEMENTE_PADRAO if args.seed is None else args.seed)
    try:
        for saida, semente in zip(saidas, lista):
            if args.tool == "gemini":
                salvar_do_gemini(baixar(gemini.montar_pedido(
                    texto, args.voice, chave, args.gemini_model, args.style)), saida)
            else:
                pedido = montar_pedido(texto, args.voice, chave, args.tool,
                                       args.language, semente, descricao=args.description)
                Path(saida).write_bytes(baixar(pedido))
            print(f"Narration saved to {saida}")
    except urllib.error.HTTPError as erro:
        if args.tool == "voicestudio":
            sys.exit(f"Voice Studio refused the request (HTTP {erro.code}). Check the voice name.")
        if args.tool == "gemini":
            sys.exit(gemini.explicar_erro(erro.code))
        sys.exit(f"ElevenLabs refused the request (HTTP {erro.code}). If the voice is from the "
                 "library, add it to My Voices and check your plan.")
    except OSError as erro:    # sem conexão, conexão caída ou demora demais
        if args.tool == "voicestudio":
            sys.exit(voicestudio.SEM_RESPOSTA)
        sys.exit(f"Could not connect: {erro}")
    except ValueError as erro:
        sys.exit(f"It didn't work: {erro}. Try again.")


if __name__ == "__main__":
    main()
