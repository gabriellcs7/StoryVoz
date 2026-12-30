"""Narrates phrase by phrase, with Libra or Voice Studio, and reports what did not pass the check.

Each phrase is recorded several times, transcribed and measured (pronunciation,
stutters, long pauses and rushing). The best version of each one is kept.
"""
import argparse
import array
import collections
import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import wave
from pathlib import Path

import check
import estimate_duration
import saved_phrases
import generate_audio
import libra
import versions_page
import pronunciation
import script
import transcriber
import voicestudio
import volume
import bundled_voices


# As vozes da skill falam português. Nos outros idiomas, uma amostra gravada na
# hora, com este texto, fixa o timbre e evita o sotaque.
TEXTO_AMOSTRA = {
    "en": "To prepare your script, find the best voice and record the result. "
          "Then listen to a few options and choose your favorite. Ready to compare?",
    "es": "Para preparar el guion, busca la mejor voz y graba el resultado. "
          "Después, escucha algunas opciones y elige tu favorita. ¿Quieres comparar?",
    "fr": "Pour préparer le texte, cherchez la meilleure voix et enregistrez le résultat. "
          "Ensuite, écoutez quelques options et choisissez. Vous voulez comparer ?",
    "it": "Per preparare il testo, cerca la voce migliore e registra il risultato. "
          "Poi ascolta alcune opzioni e scegli la tua preferita. Vuoi confrontare?",
}


def dividir_frases(texto):
    """Uma frase por item; a pergunta vai junto com a resposta, para não atropelar."""
    frases = []
    for linha in texto.splitlines():
        # Só divide antes de maiúscula, para não cortar siglas como "I.A. eu".
        frases += [f for f in re.split(r'(?<=[.!?…])\s+(?=[A-ZÀ-Ý"“¿¡])', linha.strip()) if f]
    juntas = []
    for frase in frases:
        if juntas and juntas[-1].endswith("?") and juntas[-1].count("?") == 1:
            juntas[-1] += " " + frase
        else:
            juntas.append(frase)
    return juntas


def aparar(amostras, taxa, limite=500, folga=0.08):
    """Tira o silêncio do começo e do fim (amostras de 16 bits, um canal)."""
    fortes = [i for i, valor in enumerate(amostras) if abs(valor) > limite]
    if not fortes:
        return amostras
    margem = int(taxa * folga)
    return amostras[max(0, fortes[0] - margem):fortes[-1] + margem]


def nivelar(amostras, alvo=3000, limite=500):
    """Iguala o volume das frases, que varia de uma gravação para outra."""
    fortes = [valor for valor in amostras if abs(valor) > limite]
    if not fortes:
        return amostras
    media = (sum(valor * valor for valor in fortes) / len(fortes)) ** 0.5
    pico = max(abs(valor) for valor in amostras)
    ganho = min(alvo / media, 32000 / pico)
    return array.array("h", (int(valor * ganho) for valor in amostras))


def juntar(arquivos, destino, pausa=0.25):
    """Une os WAVs, aparados e no mesmo volume, com a mesma pausa entre as frases."""
    saida, taxa = array.array("h"), None
    for arquivo in arquivos:
        with wave.open(str(arquivo)) as audio:
            if audio.getnchannels() != 1 or audio.getsampwidth() != 2:
                raise ValueError("expected mono 16-bit audio")
            if taxa not in (None, audio.getframerate()):
                raise ValueError("the clips have different sample rates")
            taxa = audio.getframerate()
            trecho = array.array("h", audio.readframes(audio.getnframes()))
        if saida:
            saida.extend([0] * int(taxa * pausa))
        saida.extend(nivelar(aparar(trecho, taxa)))
    with wave.open(str(destino), "wb") as audio:
        audio.setparams((1, 2, taxa, 0, "NONE", ""))
        audio.writeframes(saida.tobytes())


def pedido_wav(texto, voz, args, semente, velocidade=1.0):
    pedido = generate_audio.montar_pedido(texto, voz, ferramenta="voicestudio",
                                       idioma=args.language, semente=semente, genero=args.gender)
    corpo = json.loads(pedido.data)
    corpo.update(response_format="wav", speed=velocidade)
    pedido.data = json.dumps(corpo).encode()
    return pedido


def pedido_com_amostra(texto, amostra, texto_amostra, idioma, semente, velocidade=1.0):
    """Pede uma fala que imita a amostra, sem criar um perfil no programa."""
    corpo, cabecalhos = voicestudio.montar_formulario(
        {"text": texto, "ref_text": texto_amostra, "language": idioma, "num_step": 32,
         "seed": semente, "speed": velocidade, "effect_preset": "raw"}, amostra)
    return urllib.request.Request(f"{voicestudio.BASE}/generate", corpo, cabecalhos,
                                  method="POST")


def calcular_velocidade(texto, ritmo):
    velocidade = estimate_duration.RITMOS[ritmo] / estimate_duration.RITMOS["normal"]
    if "?" in texto:    # perguntas tendem a sair atropeladas
        velocidade *= 0.92
    return round(velocidade, 2)


def gravar(destino, texto, args, voz, amostra, semente):
    velocidade = calcular_velocidade(texto, args.pace)
    if amostra:
        pedido = pedido_com_amostra(texto, *amostra, args.language, semente, velocidade)
    else:
        pedido = pedido_wav(texto, voz, args, semente, velocidade)
    destino.write_bytes(generate_audio.baixar(pedido))


def narrar_frases(frases, gravar_versao, avaliar_versao, minimo, maximo, ao_concluir):
    """Grava uma versão enquanto confere a anterior.

    Cada frase tem pelo menos `minimo` versões; se nenhuma passar, até `maximo`.
    `ao_concluir(frase, versoes, escolhida)` é chamada na ordem das frases. Cada versão
    traz (passou, nota, arquivo, problemas); `escolhida` conta a partir de 1.
    """
    def concluir(frase, versoes):
        avaliadas = []
        for arquivo, conferencia in versoes:
            nota, problemas = conferencia.result()
            avaliadas.append((not problemas, nota, arquivo, problemas))
        while not any(a[0] for a in avaliadas) and len(avaliadas) < maximo:
            arquivo = gravar_versao(frase, len(avaliadas) + 1)
            nota, problemas = avaliar_versao(frase, arquivo)
            avaliadas.append((not problemas, nota, arquivo, problemas))
        melhor = max(avaliadas, key=lambda a: a[:2])
        ao_concluir(frase, avaliadas, avaliadas.index(melhor) + 1)

    fila = collections.deque()
    # Um conferente só: a transcrição já usa vários núcleos do processador.
    conferente = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    try:
        for frase in frases:
            versoes = []
            for vez in range(1, minimo + 1):
                arquivo = gravar_versao(frase, vez)
                versoes.append((arquivo, conferente.submit(avaliar_versao, frase, arquivo)))
            fila.append((frase, versoes))
            while fila and all(conferencia.done() for _, conferencia in fila[0][1]):
                concluir(*fila.popleft())
        while fila:
            concluir(*fila.popleft())
    finally:
        conferente.shutdown(cancel_futures=True)


def adicionar_opcoes_de_gravacao(parser):
    parser.add_argument("--voice", default="default", help="Voice Studio profile")
    parser.add_argument("--preset", choices=bundled_voices.carregar(),
                        help=(f"voice that comes with the skill ({bundled_voices.PRIMEIRA} by "
                              "default)"))
    parser.add_argument("--libra", choices=libra.carregar_vozes(), metavar="VOICE",
                        help="Libra voice, without Voice Studio: " + ", ".join(libra.carregar_vozes()))
    parser.add_argument("--sample", metavar="AUDIO",
                        help="up to 20 seconds of audio with the voice to use")
    parser.add_argument("--sample-text", metavar="FILE",
                        help="text spoken in --sample")
    parser.add_argument("--language", choices=["pt", "en", "es", "fr", "it"],
                        help="pt by default")
    parser.add_argument("--pace", choices=estimate_duration.RITMOS,
                        help="normal by default")
    parser.add_argument("--takes", type=int, choices=range(1, 7), default=3)
    parser.add_argument("--quick", action="store_true",
                        help="keeps the first approved version of each phrase (for drafts)")


def conferir_amostra(parser, args):
    if bool(args.sample) != bool(args.sample_text):
        parser.error("use --sample and --sample-text together")
    if (args.voice != "default") + bool(args.sample) + bool(args.preset) + bool(args.libra) > 1:
        parser.error("choose only one voice: --libra, --preset, --voice or --sample")
    if args.sample and not Path(args.sample).is_file():
        parser.error("the --sample audio was not found")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="script as text (UTF-8)")
    parser.add_argument("--output", default="narration.mp3")
    adicionar_opcoes_de_gravacao(parser)
    parser.add_argument("--reuse", metavar="NARRATION",
                        help=("previous narration: keeps the voice and the phrases that didn't "
                              "change"))
    parser.add_argument("--redo", type=int, nargs="+", default=[], metavar="N",
                        help="numbers of the phrases to record again, with --reuse")
    parser.add_argument("--choose", nargs="+", default=[], metavar="N:V",
                        help="uses another recorded version: 2:3 is phrase 2, version 3")
    parser.add_argument("--model", default=transcriber.MODELO, help="faster-whisper model")
    parser.add_argument("--download-model", action="store_true")
    parser.add_argument("--check-only", metavar="AUDIO",
                        help="only measures existing audio, without recording anything")
    voicestudio.adicionar_confirmacao(parser)
    args = parser.parse_args()
    conferir_amostra(parser, args)
    if (args.redo or args.choose) and not args.reuse:
        parser.error("give the previous narration in --reuse")
    if args.reuse and (args.voice != "default" or args.preset or args.libra or args.language
                            or args.sample or args.pace):
        parser.error("--reuse already keeps the voice, language and pace of the previous narration")
    if not (args.check_only or args.reuse or args.libra):
        voicestudio.exigir_confirmacao(args.confirm)

    texto, tempos = script.ler_com_tempos(args.file)
    try:
        dicionario = pronunciation.carregar()
    except (OSError, ValueError) as erro:
        sys.exit(f"Could not read {pronunciation.CAMINHO}: {erro}")

    if args.check_only or not args.reuse:
        args.language, args.pace = args.language or "pt", args.pace or "normal"
        padrao = args.preset or bundled_voices.PRIMEIRA
        vozes = libra.carregar_vozes() if args.libra else bundled_voices.carregar()
        args.gender = vozes[args.libra or padrao]["gender"]
    if args.check_only:
        ouvir = transcriber.carregar_ouvinte(args.model, args.download_model)
        _, problemas = check.avaliar(texto, ouvir(args.check_only, args.language),
                                        pronunciation.aplicar(texto, dicionario), args.language)
        print("\n".join(problemas) or "No defects found.")
        sys.exit(2 if problemas else 0)

    saida = Path(args.output)
    pasta_frases = saved_phrases.pasta_de(saida)
    for caminho in (saida, pasta_frases):
        if caminho.exists():
            sys.exit(f"{caminho} already exists. Choose another name in --output.")
    motor = "libra" if args.libra else "voicestudio"
    if args.reuse:
        try:
            pasta_antiga, antiga = saved_phrases.abrir(args.reuse)
        except (OSError, ValueError):
            sys.exit("The saved phrases for this narration were not found.")
        args.voice, args.gender, args.language = antiga["voz"], antiga["genero"], antiga["idioma"]
        args.pace, motor = antiga.get("ritmo", "normal"), antiga.get("motor", "voicestudio")
    if motor == "libra":
        dicionario = pronunciation.para_libra(dicionario, args.language)
    itens = [(numero, frase, pronunciation.aplicar(frase, dicionario))
             for numero, frase in enumerate(texto.splitlines() if tempos else dividir_frases(texto), 1)]
    if any(not 1 <= numero <= len(itens) for numero in args.redo):
        sys.exit(f"The script has {len(itens)} phrases. Check the numbers in --redo.")

    amostra, prontos, pendentes = None, [], [(item, 0) for item in itens]
    if args.reuse:
        try:
            saved_phrases.escolher(antiga["frases"], args.choose)
        except ValueError as erro:
            sys.exit(f"Invalid choice: {erro}.")
        prontos, pendentes = saved_phrases.separar(itens, antiga["frases"], args.redo)
        if antiga["amostra"]:
            amostra = (pasta_antiga / antiga["amostra"], antiga["texto_amostra"])
        nada_novo = not (pendentes or args.choose) and len(prontos) == len(antiga["frases"])
        if nada_novo and antiga.get("completa", True):
            sys.exit("Nothing changed in the script. Use --redo to record a phrase again.")
    ouvir = None
    if pendentes:    # trocar de versão não grava nada, então dispensa os programas de voz
        if motor == "voicestudio":
            voicestudio.exigir_confirmacao(args.confirm)
        elif libra.faltando():
            sys.exit(libra.FALTA)
        ouvir = transcriber.carregar_ouvinte(args.model, args.download_model)
        if motor == "libra":
            gravar_libra = libra.carregar_narrador()
    elif not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found.")
    if args.sample:
        falado = script.ler(args.sample_text)
        amostra = (Path(args.sample), pronunciation.aplicar(falado, dicionario))
    voz = args.libra or args.voice
    if voz == "default" and not amostra and args.language == "pt":
        amostra = bundled_voices.amostra(padrao)

    reprovadas, novas = [], None
    with tempfile.TemporaryDirectory() as temporaria:
        pasta = Path(temporaria)
        try:
            if voz == "default" and not amostra:
                # Sem uma amostra, a voz mudaria de timbre a cada frase.
                amostra = (pasta / "amostra.wav", TEXTO_AMOSTRA[args.language])
                amostra[0].write_bytes(generate_audio.baixar(
                    pedido_wav(amostra[1], voz, args, generate_audio.SEMENTE_PADRAO)))
            novas = saved_phrases.Guardadas(pasta_frases, voz, args.gender, args.language,
                                                amostra, args.pace, motor)
            for (numero, frase, falada), dados in prontos:
                versoes = [(pasta_antiga / v["arquivo"], v["problemas"]) for v in dados["versoes"]]
                novas.guardar(numero, frase, falada, versoes, dados["escolhida"], dados["semente"])
                print(f"kept     {numero}. {frase}", flush=True)

            def gravar_versao(pendente, vez):
                (numero, _, falada), ultima = pendente
                arquivo = pasta / f"{numero}-{ultima + vez}.wav"
                if motor == "libra":
                    gravar_libra(arquivo, falada, voz, args.language, ultima + vez, args.pace)
                else:
                    gravar(arquivo, falada, args, voz, amostra, ultima + vez)
                return arquivo

            def avaliar_versao(pendente, arquivo):
                _, frase, falada = pendente[0]
                return check.avaliar(frase, ouvir(arquivo, args.language), falada, args.language)

            def ao_concluir(pendente, versoes, escolhida):
                numero, frase, falada = pendente[0]
                passou, _, _, problemas = versoes[escolhida - 1]
                # Guarda a maior semente possível, para refazer sempre trazer algo novo.
                novas.guardar(numero, frase, falada, [versao[2:] for versao in versoes], escolhida,
                              pendente[1] + 2 * args.takes,
                              copiar=lambda origem, destino: juntar([origem], destino))
                if not passou:
                    reprovadas.append(numero)
                print(f"{'ok      ' if passou else 'CHECK   '} {numero}. {frase}", flush=True)
                for problema in problemas:
                    print(f"            {problema}", flush=True)

            narrar_frases(pendentes, gravar_versao, avaliar_versao,
                          1 if args.quick else args.takes, 2 * args.takes, ao_concluir)
        except OSError as erro:
            if isinstance(erro, urllib.error.HTTPError):
                aviso = (f"Voice Studio refused the request (HTTP {erro.code}). Check the chosen "
                         "voice.")
            elif motor == "libra":
                aviso = f"The recording stopped: {erro}"
            else:
                aviso = voicestudio.SEM_RESPOSTA
            if novas and novas.dados["frases"]:
                aviso += (f"\nThe finished phrases are in {pasta_frases}. Continue where it "
                          "stopped with --reuse and that folder, and another name in --output.")
            sys.exit(aviso)

        unido = pasta / "unido.wav"
        juntar(novas.arquivos(), unido)
        volume.ajustar(unido, saida)
        novas.concluir()
    pagina = versions_page.salvar(pasta_frases, novas.dados, saida.name)
    print(f"To listen and choose the versions, open {pagina}")
    if tempos:
        print("To put each line on its scene, use place_on_video.py.")
    print(f"Narration saved to {saida}. Phrases to check by ear: {len(reprovadas)}.")
    sys.exit(2 if reprovadas else 0)


if __name__ == "__main__":
    main()
