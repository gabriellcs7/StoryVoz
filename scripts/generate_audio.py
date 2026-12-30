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
    parser.add_argument("arquivo", help=tr("roteiro em texto (UTF-8)"))
    parser.add_argument("--ferramenta", choices=LIMITES, default="elevenlabs")
    parser.add_argument("--voz", default="default",
                        help=tr("voice_id da ElevenLabs, perfil do Voice Studio ou voz do Gemini: ")
                             + ", ".join(gemini.VOZES))
    parser.add_argument("--saida", default="narracao.mp3")
    parser.add_argument("--idioma", choices=["pt", "en", "es", "fr", "it"], default="pt",
                        help=tr("idioma do roteiro (usado no Voice Studio)"))
    parser.add_argument("--descricao",
                        help=tr('cria uma voz, como "male, middle-aged, low pitch" (só no Voice Studio)'))
    parser.add_argument("--estilo",
                        help=tr('como falar, em inglês: "warm and cheerful" (só no Gemini)'))
    parser.add_argument("--modelo-gemini", choices=gemini.MODELOS, default="flash")
    parser.add_argument("--sem-dicionario", action="store_true",
                        help=tr("não aplica o dicionário de pronúncia"))
    parser.add_argument("--semente", type=int, help=tr("troque o número para gerar outra versão"))
    voicestudio.adicionar_confirmacao(
        parser, tr("autoriza gastar créditos na ElevenLabs, usar o Gemini ou o Voice Studio"))
    parser.add_argument("--variacoes", type=int, choices=range(1, 6), default=1,
                        help=tr("versões para escolher (só no Voice Studio)"))
    args = parser.parse_args()
    if args.variacoes > 1 and args.ferramenta != "voicestudio":
        parser.error(tr("--variacoes é só para o Voice Studio, para não gastar créditos nem o "
                        "limite do dia"))

    if args.ferramenta == "voicestudio" and (args.voz == "default") == (not args.descricao):
        parser.error(tr("no Voice Studio, use --descricao ou --voz; para as vozes que vêm com a "
                        "skill, use narrate.py"))

    texto = script.ler(args.arquivo)
    if not args.sem_dicionario:
        try:
            texto = pronunciation.aplicar(texto, pronunciation.carregar())
        except (OSError, ValueError) as erro:
            sys.exit(tr("Não consegui ler {caminho}: {erro}", caminho=pronunciation.CAMINHO, erro=erro))
    saidas = nomes_de_saida(args.saida, args.variacoes)
    for saida in saidas:
        if os.path.exists(saida):
            sys.exit(tr("{saida} já existe. Escolha outro nome em --saida.", saida=saida))
    limite = LIMITES[args.ferramenta]
    if len(texto) > limite:
        sys.exit(tr("Roteiro longo demais: o limite é de {limite} caracteres.", limite=limite))
    chave = None
    if args.ferramenta == "voicestudio":
        voicestudio.exigir_confirmacao(args.confirmar)
    else:
        if args.voz == "default":
            sys.exit(tr("Informe a voz com --voz."))
        if args.ferramenta == "gemini":
            if not shutil.which("ffmpeg"):
                sys.exit(tr("Não encontrei o ffmpeg."))
            if not args.confirmar:
                sys.exit(tr("{aviso}\nSe a pessoa concordar, rode de novo com --confirmar.",
                            aviso=gemini.AVISO))
        elif not args.confirmar:
            sys.exit(tr("Isso vai gastar créditos ({total} caracteres). Rode de novo com --confirmar.", total=len(texto)))
        variavel = gemini.CHAVE if args.ferramenta == "gemini" else "ELEVENLABS_API_KEY"
        chave = os.environ.get(variavel)
        if not chave:
            sys.exit(tr("Defina a variável de ambiente {variavel}.", variavel=variavel))

    if args.variacoes == 1:
        lista = [args.semente]
    else:
        lista = sementes(args.variacoes, SEMENTE_PADRAO if args.semente is None else args.semente)
    try:
        for saida, semente in zip(saidas, lista):
            if args.ferramenta == "gemini":
                salvar_do_gemini(baixar(gemini.montar_pedido(
                    texto, args.voz, chave, args.modelo_gemini, args.estilo)), saida)
            else:
                pedido = montar_pedido(texto, args.voz, chave, args.ferramenta,
                                       args.idioma, semente, descricao=args.descricao)
                Path(saida).write_bytes(baixar(pedido))
            print(tr("Narração salva em {saida}", saida=saida))
    except urllib.error.HTTPError as erro:
        if args.ferramenta == "voicestudio":
            sys.exit(tr("O Voice Studio recusou o pedido (HTTP {code}). Confira o nome da voz.",
                        code=erro.code))
        if args.ferramenta == "gemini":
            sys.exit(gemini.explicar_erro(erro.code))
        sys.exit(tr("A ElevenLabs recusou o pedido (HTTP {code}). Se a voz é da biblioteca, "
                    "adicione-a em My Voices e confira o plano.", code=erro.code))
    except OSError as erro:    # sem conexão, conexão caída ou demora demais
        if args.ferramenta == "voicestudio":
            sys.exit(voicestudio.SEM_RESPOSTA)
        sys.exit(tr("Não foi possível conectar: {erro}", erro=erro))
    except ValueError as erro:
        sys.exit(tr("Não deu certo: {erro}. Tente de novo.", erro=erro))


if __name__ == "__main__":
    main()
