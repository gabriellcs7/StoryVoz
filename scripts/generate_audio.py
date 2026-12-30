"""Gera a narração em MP3 pela ElevenLabs, pelo Google Gemini ou pelo Voice Studio local."""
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
from lingua import tr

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
        sys.exit(tr("Não consegui converter o áudio, mas a gravação está em {bruto}", bruto=bruto))
    bruto.unlink()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    parser.add_argument("file", help=tr("roteiro em texto (UTF-8)"))
    parser.add_argument("--tool", choices=LIMITES, default="elevenlabs")
    parser.add_argument("--voice", default="default",
                        help=tr("voice_id da ElevenLabs, perfil do Voice Studio ou voz do Gemini: ")
                             + ", ".join(gemini.VOZES))
    parser.add_argument("--output", default="narracao.mp3")
    parser.add_argument("--language", choices=["pt", "en", "es", "fr", "it"], default="pt",
                        help=tr("idioma do roteiro (usado no Voice Studio)"))
    parser.add_argument("--description",
                        help=tr('cria uma voz, como "male, middle-aged, low pitch" (só no Voice Studio)'))
    parser.add_argument("--style",
                        help=tr('como falar, em inglês: "warm and cheerful" (só no Gemini)'))
    parser.add_argument("--gemini-model", choices=gemini.MODELOS, default="flash")
    parser.add_argument("--no-dictionary", action="store_true",
                        help=tr("não aplica o dicionário de pronúncia"))
    parser.add_argument("--seed", type=int, help=tr("troque o número para gerar outra versão"))
    voicestudio.adicionar_confirmacao(
        parser, tr("autoriza gastar créditos na ElevenLabs, usar o Gemini ou o Voice Studio"))
    parser.add_argument("--variations", type=int, choices=range(1, 6), default=1,
                        help=tr("versões para escolher (só no Voice Studio)"))
    args = parser.parse_args()
    if args.variations > 1 and args.tool != "voicestudio":
        parser.error(tr("--variations é só para o Voice Studio, para não gastar créditos nem o "
                        "limite do dia"))

    if args.tool == "voicestudio" and (args.voice == "default") == (not args.description):
        parser.error(tr("no Voice Studio, use --description ou --voice; para as vozes que vêm com a "
                        "skill, use narrate.py"))

    texto = script.ler(args.file)
    if not args.no_dictionary:
        try:
            texto = pronunciation.aplicar(texto, pronunciation.carregar())
        except (OSError, ValueError) as erro:
            sys.exit(tr("Não consegui ler {caminho}: {erro}", caminho=pronunciation.CAMINHO, erro=erro))
    saidas = nomes_de_saida(args.output, args.variations)
    for saida in saidas:
        if os.path.exists(saida):
            sys.exit(tr("{saida} já existe. Escolha outro nome em --output.", saida=saida))
    limite = LIMITES[args.tool]
    if len(texto) > limite:
        sys.exit(tr("Roteiro longo demais: o limite é de {limite} caracteres.", limite=limite))
    chave = None
    if args.tool == "voicestudio":
        voicestudio.exigir_confirmacao(args.confirm)
    else:
        if args.voice == "default":
            sys.exit(tr("Informe a voz com --voice."))
        if args.tool == "gemini":
            if not shutil.which("ffmpeg"):
                sys.exit(tr("Não encontrei o ffmpeg."))
            if not args.confirm:
                sys.exit(tr("{aviso}\nSe a pessoa concordar, rode de novo com --confirm.",
                            aviso=gemini.AVISO))
        elif not args.confirm:
            sys.exit(tr("Isso vai gastar créditos ({total} caracteres). Rode de novo com --confirm.", total=len(texto)))
        variavel = gemini.CHAVE if args.tool == "gemini" else "ELEVENLABS_API_KEY"
        chave = os.environ.get(variavel)
        if not chave:
            sys.exit(tr("Defina a variável de ambiente {variavel}.", variavel=variavel))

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
            print(tr("Narração salva em {saida}", saida=saida))
    except urllib.error.HTTPError as erro:
        if args.tool == "voicestudio":
            sys.exit(tr("O Voice Studio recusou o pedido (HTTP {code}). Confira o nome da voz.",
                        code=erro.code))
        if args.tool == "gemini":
            sys.exit(gemini.explicar_erro(erro.code))
        sys.exit(tr("A ElevenLabs recusou o pedido (HTTP {code}). Se a voz é da biblioteca, "
                    "adicione-a em My Voices e confira o plano.", code=erro.code))
    except OSError as erro:    # sem conexão, conexão caída ou demora demais
        if args.tool == "voicestudio":
            sys.exit(voicestudio.SEM_RESPOSTA)
        sys.exit(tr("Não foi possível conectar: {erro}", erro=erro))
    except ValueError as erro:
        sys.exit(tr("Não deu certo: {erro}. Tente de novo.", erro=erro))


if __name__ == "__main__":
    main()
