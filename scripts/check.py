"""Mede os defeitos de uma narração a partir do que foi ouvido nela.

Cada palavra ouvida é uma tupla (texto, início, fim, confiança).
"""
import difflib
import re
import unicodedata

from lingua import tr

PAUSA_NO_MEIO = 0.45    # segundos sem pontuação: travou
PAUSA_LONGA = 0.9       # segundos, mesmo com pontuação: demorou
RITMO_LENTO = 3.6       # sílabas por segundo de fala
RITMO_RAPIDO = 7.0
ERRO_TOLERADO = 0.08    # fração do texto que a transcrição pode errar
CONFIANCA_MINIMA = 0.35


# De 0 a 20: a transcrição costuma trocar esses números por algarismos.
NUMEROS = {
    "pt": "zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze "
          "quinze dezesseis dezessete dezoito dezenove vinte",
    "en": "zero one two three four five six seven eight nine ten eleven twelve thirteen "
          "fourteen fifteen sixteen seventeen eighteen nineteen twenty",
    "es": "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce "
          "quince dieciséis diecisiete dieciocho diecinueve veinte",
    "fr": "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze "
          "quinze seize dix-sept dix-huit dix-neuf vingt",
    "it": "zero uno due tre quattro cinque sei sette otto nove dieci undici dodici tredici "
          "quattordici quindici sedici diciassette diciotto diciannove venti",
}
DEZENAS = "vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()


def por_extenso(numero, idioma="pt"):
    """Até 20 em todos os idiomas e até 99 em português; o resto fica em algarismos."""
    n = int(numero)
    nomes = NUMEROS[idioma].split()
    if n <= 20:
        return nomes[n]
    if idioma == "pt" and n < 100:
        return DEZENAS[n // 10 - 2] + (" e " + nomes[n % 10] if n % 10 else "")
    return numero


def sem_acentos(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def numeros_por_extenso(texto, idioma):
    return re.sub(r"\d+", lambda m: por_extenso(m.group(0), idioma), texto)


def som(texto, idioma="pt"):
    """Só as letras, sem acentos nem repetições: aproxima grafias que soam igual."""
    texto = numeros_por_extenso(texto, idioma)
    letras = "".join(c for c in sem_acentos(texto) if c.isalnum())
    return re.sub(r"(\D)\1", r"\1", letras)


def silabas(texto, idioma="pt"):
    texto = sem_acentos(numeros_por_extenso(texto, idioma))
    # Cada algarismo que sobrar (números grandes) vale cerca de duas sílabas.
    return len(re.findall(r"[aeiouy]+", texto)) + 2 * len(re.findall(r"\d", texto))


def taxa_de_erro(esperado, ouvido, idioma="pt"):
    a, b = som(esperado, idioma), som(ouvido, idioma)
    return 1 - difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def avaliar(texto, palavras, falado=None, idioma="pt"):
    """Devolve (nota, problemas). Nota 0 é o melhor possível.

    `falado` é o texto com o dicionário de pronúncia aplicado; vale o mais
    parecido com o que se ouviu, entre ele e o original.
    """
    if not palavras:
        return -100.0, [tr("não se ouviu fala")]
    problemas, nota = [], 0.0

    ouvido = " ".join(p[0].strip() for p in palavras)
    erro = min(taxa_de_erro(t, ouvido, idioma) for t in (texto, falado or texto))
    if erro > ERRO_TOLERADO:
        problemas.append(tr('pronúncia: ouvi "{ouvido}"', ouvido=ouvido))
    nota -= 14 * erro

    # A transcrição põe "?" conforme a entonação e as palavras: é uma pista, não uma certeza.
    perguntas, ouvidas = (len(re.findall(r"\?+", t)) for t in (texto, ouvido))
    if ouvidas < perguntas:
        problemas.append(tr("pergunta: pode ter soado como afirmação"))
        nota -= 0.5

    pausado = 0.0
    for atual, proxima in zip(palavras, palavras[1:]):
        pausa = proxima[1] - atual[2]
        if pausa < 0.12:
            continue
        pausado += pausa
        pontuada = atual[0].rstrip().endswith((".", ",", "!", "?", ":", ";", "…"))
        limite = PAUSA_LONGA if pontuada else PAUSA_NO_MEIO
        if pausa > limite:
            tipo = tr("demora") if pontuada else tr("travamento")
            problemas.append(tr('{tipo}: {pausa:.1f}s depois de "{palavra}"', tipo=tipo,
                                pausa=pausa, palavra=atual[0].strip()))
            nota -= 1 + (pausa - limite)

    tempo = max(0.2, palavras[-1][2] - palavras[0][1] - pausado)
    quantas = silabas(texto, idioma)
    ritmo = quantas / tempo
    if quantas >= 6:    # em frases muito curtas a conta não é confiável
        if ritmo < RITMO_LENTO:
            problemas.append(tr("fala arrastada ({ritmo:.1f} sílabas/s)", ritmo=ritmo))
            nota -= RITMO_LENTO - ritmo
        elif ritmo > RITMO_RAPIDO:
            problemas.append(tr("fala atropelada ({ritmo:.1f} sílabas/s)", ritmo=ritmo))
            nota -= ritmo - RITMO_RAPIDO

    # Se uma palavra do dicionário foi ouvida com a escrita certa, a pronúncia funcionou:
    # nomes e termos estrangeiros costumam ter confiança baixa mesmo assim.
    entendidas = ({som(p, idioma) for p in texto.split()}
                  - {som(p, idioma) for p in (falado or texto).split()})
    fracas = [p[0].strip() for p in palavras
              if p[3] < CONFIANCA_MINIMA and som(p[0], idioma) not in entendidas]
    if fracas:
        problemas.append(tr("palavra pouco clara: ") + ", ".join(fracas))
        nota -= 0.3 * len(fracas)
    return round(nota, 2), problemas
