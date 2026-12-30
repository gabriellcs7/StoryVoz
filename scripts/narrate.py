"""Narra frase por frase, na Libra ou no Voice Studio, e só entrega o que passou na conferência.

Cada frase é gravada várias vezes, transcrita e medida (pronúncia,
travamentos, demora e atropelo). Fica a melhor versão de cada uma.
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
from lingua import tr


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
                raise ValueError(tr("esperava áudio de um canal e 16 bits"))
            if taxa not in (None, audio.getframerate()):
                raise ValueError(tr("os trechos têm taxas diferentes"))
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
                                       idioma=args.idioma, semente=semente, genero=args.genero)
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
    velocidade = calcular_velocidade(texto, args.ritmo)
    if amostra:
        pedido = pedido_com_amostra(texto, *amostra, args.idioma, semente, velocidade)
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
    parser.add_argument("--voz", default="default", help=tr("perfil do Voice Studio"))
    parser.add_argument("--padrao", choices=bundled_voices.carregar(),
                        help=tr("voz que vem com a skill ({primeira} se não informar)",
                                primeira=bundled_voices.PRIMEIRA))
    parser.add_argument("--libra", choices=libra.carregar_vozes(), metavar="VOZ",
                        help=tr("voz da Libra, sem o Voice Studio: ") + ", ".join(libra.carregar_vozes()))
    parser.add_argument("--amostra", metavar="AUDIO",
                        help=tr("áudio de até 20 segundos com a voz a usar"))
    parser.add_argument("--texto-amostra", metavar="ARQUIVO",
                        help=tr("texto falado em --amostra"))
    parser.add_argument("--idioma", choices=["pt", "en", "es", "fr", "it"],
                        help=tr("pt se não informar"))
    parser.add_argument("--ritmo", choices=estimate_duration.RITMOS,
                        help=tr("normal se não informar"))
    parser.add_argument("--tentativas", type=int, choices=range(1, 7), default=3)
    parser.add_argument("--rapido", action="store_true",
                        help=tr("fica com a primeira versão aprovada de cada frase (para rascunhos)"))


def conferir_amostra(parser, args):
    if bool(args.amostra) != bool(args.texto_amostra):
        parser.error(tr("use --amostra e --texto-amostra juntos"))
    if (args.voz != "default") + bool(args.amostra) + bool(args.padrao) + bool(args.libra) > 1:
        parser.error(tr("escolha só uma voz: --libra, --padrao, --voz ou --amostra"))
    if args.amostra and not Path(args.amostra).is_file():
        parser.error(tr("não encontrei o áudio de --amostra"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    parser.add_argument("arquivo", help=tr("roteiro em texto (UTF-8)"))
    parser.add_argument("--saida", default="narracao.mp3")
    adicionar_opcoes_de_gravacao(parser)
    parser.add_argument("--aproveitar", metavar="NARRACAO",
                        help=tr("narração anterior: mantém a voz e as frases que não mudaram"))
    parser.add_argument("--refazer", type=int, nargs="+", default=[], metavar="N",
                        help=tr("números das frases a gravar de novo, com --aproveitar"))
    parser.add_argument("--escolher", nargs="+", default=[], metavar="N:V",
                        help=tr("usa outra versão já gravada: 2:3 é a frase 2, versão 3"))
    parser.add_argument("--modelo", default=transcriber.MODELO, help=tr("modelo do faster-whisper"))
    parser.add_argument("--baixar-modelo", action="store_true")
    parser.add_argument("--so-conferir", metavar="AUDIO",
                        help=tr("só mede um áudio já pronto, sem gravar nada"))
    voicestudio.adicionar_confirmacao(parser)
    args = parser.parse_args()
    conferir_amostra(parser, args)
    if (args.refazer or args.escolher) and not args.aproveitar:
        parser.error(tr("informe a narração anterior em --aproveitar"))
    if args.aproveitar and (args.voz != "default" or args.padrao or args.libra or args.idioma
                            or args.amostra or args.ritmo):
        parser.error(tr("--aproveitar já mantém a voz, o idioma e o ritmo da narração anterior"))
    if not (args.so_conferir or args.aproveitar or args.libra):
        voicestudio.exigir_confirmacao(args.confirmar)

    texto, tempos = script.ler_com_tempos(args.arquivo)
    try:
        dicionario = pronunciation.carregar()
    except (OSError, ValueError) as erro:
        sys.exit(tr("Não consegui ler {caminho}: {erro}", caminho=pronunciation.CAMINHO, erro=erro))

    if args.so_conferir or not args.aproveitar:
        args.idioma, args.ritmo = args.idioma or "pt", args.ritmo or "normal"
        padrao = args.padrao or bundled_voices.PRIMEIRA
        vozes = libra.carregar_vozes() if args.libra else bundled_voices.carregar()
        args.genero = vozes[args.libra or padrao]["gender"]
    if args.so_conferir:
        ouvir = transcriber.carregar_ouvinte(args.modelo, args.baixar_modelo)
        _, problemas = check.avaliar(texto, ouvir(args.so_conferir, args.idioma),
                                        pronunciation.aplicar(texto, dicionario), args.idioma)
        print("\n".join(problemas) or tr("Nenhum defeito encontrado."))
        sys.exit(2 if problemas else 0)

    saida = Path(args.saida)
    pasta_frases = saved_phrases.pasta_de(saida)
    for caminho in (saida, pasta_frases):
        if caminho.exists():
            sys.exit(tr("{caminho} já existe. Escolha outro nome em --saida.", caminho=caminho))
    motor = "libra" if args.libra else "voicestudio"
    if args.aproveitar:
        try:
            pasta_antiga, antiga = saved_phrases.abrir(args.aproveitar)
        except (OSError, ValueError):
            sys.exit(tr("Não encontrei as frases guardadas dessa narração."))
        args.voz, args.genero, args.idioma = antiga["voz"], antiga["genero"], antiga["idioma"]
        args.ritmo, motor = antiga.get("ritmo", "normal"), antiga.get("motor", "voicestudio")
    if motor == "libra":
        dicionario = pronunciation.para_libra(dicionario, args.idioma)
    itens = [(numero, frase, pronunciation.aplicar(frase, dicionario))
             for numero, frase in enumerate(texto.splitlines() if tempos else dividir_frases(texto), 1)]
    if any(not 1 <= numero <= len(itens) for numero in args.refazer):
        sys.exit(tr("O roteiro tem {total} frases. Confira os números em --refazer.",
                    total=len(itens)))

    amostra, prontos, pendentes = None, [], [(item, 0) for item in itens]
    if args.aproveitar:
        try:
            saved_phrases.escolher(antiga["frases"], args.escolher)
        except ValueError as erro:
            sys.exit(tr("Escolha inválida: {erro}.", erro=erro))
        prontos, pendentes = saved_phrases.separar(itens, antiga["frases"], args.refazer)
        if antiga["amostra"]:
            amostra = (pasta_antiga / antiga["amostra"], antiga["texto_amostra"])
        nada_novo = not (pendentes or args.escolher) and len(prontos) == len(antiga["frases"])
        if nada_novo and antiga.get("completa", True):
            sys.exit(tr("Nada mudou no roteiro. Use --refazer para gravar uma frase de novo."))
    ouvir = None
    if pendentes:    # trocar de versão não grava nada, então dispensa os programas de voz
        if motor == "voicestudio":
            voicestudio.exigir_confirmacao(args.confirmar)
        elif libra.faltando():
            sys.exit(libra.FALTA)
        ouvir = transcriber.carregar_ouvinte(args.modelo, args.baixar_modelo)
        if motor == "libra":
            gravar_libra = libra.carregar_narrador()
    elif not shutil.which("ffmpeg"):
        sys.exit(tr("Não encontrei o ffmpeg."))
    if args.amostra:
        falado = script.ler(args.texto_amostra)
        amostra = (Path(args.amostra), pronunciation.aplicar(falado, dicionario))
    voz = args.libra or args.voz
    if voz == "default" and not amostra and args.idioma == "pt":
        amostra = bundled_voices.amostra(padrao)

    reprovadas, novas = [], None
    with tempfile.TemporaryDirectory() as temporaria:
        pasta = Path(temporaria)
        try:
            if voz == "default" and not amostra:
                # Sem uma amostra, a voz mudaria de timbre a cada frase.
                amostra = (pasta / "amostra.wav", TEXTO_AMOSTRA[args.idioma])
                amostra[0].write_bytes(generate_audio.baixar(
                    pedido_wav(amostra[1], voz, args, generate_audio.SEMENTE_PADRAO)))
            novas = saved_phrases.Guardadas(pasta_frases, voz, args.genero, args.idioma,
                                                amostra, args.ritmo, motor)
            for (numero, frase, falada), dados in prontos:
                versoes = [(pasta_antiga / v["arquivo"], v["problemas"]) for v in dados["versoes"]]
                novas.guardar(numero, frase, falada, versoes, dados["escolhida"], dados["semente"])
                print(f"{tr('mantida ')} {numero}. {frase}", flush=True)

            def gravar_versao(pendente, vez):
                (numero, _, falada), ultima = pendente
                arquivo = pasta / f"{numero}-{ultima + vez}.wav"
                if motor == "libra":
                    gravar_libra(arquivo, falada, voz, args.idioma, ultima + vez, args.ritmo)
                else:
                    gravar(arquivo, falada, args, voz, amostra, ultima + vez)
                return arquivo

            def avaliar_versao(pendente, arquivo):
                _, frase, falada = pendente[0]
                return check.avaliar(frase, ouvir(arquivo, args.idioma), falada, args.idioma)

            def ao_concluir(pendente, versoes, escolhida):
                numero, frase, falada = pendente[0]
                passou, _, _, problemas = versoes[escolhida - 1]
                # Guarda a maior semente possível, para refazer sempre trazer algo novo.
                novas.guardar(numero, frase, falada, [versao[2:] for versao in versoes], escolhida,
                              pendente[1] + 2 * args.tentativas,
                              copiar=lambda origem, destino: juntar([origem], destino))
                if not passou:
                    reprovadas.append(numero)
                print(f"{'ok      ' if passou else tr('CONFERIR')} {numero}. {frase}", flush=True)
                for problema in problemas:
                    print(f"            {problema}", flush=True)

            narrar_frases(pendentes, gravar_versao, avaliar_versao,
                          1 if args.rapido else args.tentativas, 2 * args.tentativas, ao_concluir)
        except OSError as erro:
            if isinstance(erro, urllib.error.HTTPError):
                aviso = tr("O Voice Studio recusou o pedido (HTTP {code}). Confira a voz escolhida.", code=erro.code)
            elif motor == "libra":
                aviso = tr("A gravação parou: {erro}", erro=erro)
            else:
                aviso = voicestudio.SEM_RESPOSTA
            if novas and novas.dados["frases"]:
                aviso += (tr("\nAs frases prontas estão em {pasta_frases}. Continue de onde parou com "
                             "--aproveitar e essa pasta, e outro nome em --saida.", pasta_frases=pasta_frases))
            sys.exit(aviso)

        unido = pasta / "unido.wav"
        juntar(novas.arquivos(), unido)
        volume.ajustar(unido, saida)
        novas.concluir()
    pagina = versions_page.salvar(pasta_frases, novas.dados, saida.name)
    print(tr("Para ouvir e escolher as versões, abra {pagina}", pagina=pagina))
    if tempos:
        print(tr("Para pôr cada fala na cena dela, use place_on_video.py."))
    print(tr("Narração salva em {saida}. Frases para conferir de ouvido: {total}.", saida=saida,
             total=len(reprovadas)))
    sys.exit(2 if reprovadas else 0)


if __name__ == "__main__":
    main()
