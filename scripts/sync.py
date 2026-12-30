"""Acerta os tempos das legendas usando as pausas do áudio."""
import re
import subprocess

from lingua import tr


def ler_pausas(saida):
    """Lê a saída do filtro silencedetect do ffmpeg: duração e silêncios."""
    achado = re.search(r"Duration: (\d+):(\d+):([\d.]+)", saida)
    if not achado:
        raise ValueError(tr("não consegui ler a duração do áudio"))
    horas, minutos, segundos = achado.groups()
    duracao = int(horas) * 3600 + int(minutos) * 60 + float(segundos)
    inicios = [max(0.0, float(x)) for x in re.findall(r"silence_start: (-?[\d.]+)", saida)]
    fins = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", saida)]
    if len(fins) < len(inicios):
        fins.append(duracao)  # silêncio que vai até o final
    return duracao, list(zip(inicios, fins))


def analisar(caminho):
    comando = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(caminho),
               "-af", "silencedetect=noise=-35dB:d=0.2", "-f", "null", "-"]
    resultado = subprocess.run(comando, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", check=True)
    return ler_pausas(resultado.stderr)


def trechos_de_fala(duracao, pausas):
    trechos, atual = [], 0.0
    for inicio, fim in pausas:
        if inicio - atual > 0.05:
            trechos.append((atual, inicio))
        atual = max(atual, fim)
    if duracao - atual > 0.05:
        trechos.append((atual, duracao))
    return trechos


def tempos(blocos, duracao, pausas, tolerancia=1.5):
    """Devolve (início, fim) de cada bloco.

    Fins de frase ou de oração se prendem à pausa mais próxima; o resto é
    dividido pelo tamanho do texto, contando só o tempo em que há fala.
    """
    trechos = trechos_de_fala(duracao, pausas)
    if not blocos or not trechos:
        return []
    fala = sum(fim - inicio for inicio, fim in trechos)

    # Posição de cada pausa interna, medida em tempo de fala.
    posicoes, acumulado = [], 0.0
    for inicio, fim in trechos[:-1]:
        acumulado += fim - inicio
        posicoes.append(acumulado)

    pesos = [len(bloco) for bloco in blocos]
    total = sum(pesos)
    ancoras, proxima, soma = {0: 0.0, len(blocos): fala}, 0, 0
    for i, bloco in enumerate(blocos[:-1], 1):
        soma += pesos[i - 1]
        if not bloco.rstrip().endswith((".", "!", "?", "…", ",", ";", ":")):
            continue
        esperado = fala * soma / total
        candidatas = [(abs(p - esperado), j) for j, p in enumerate(posicoes)
                      if j >= proxima and abs(p - esperado) <= tolerancia]
        if candidatas:
            _, j = min(candidatas)
            ancoras[i], proxima = posicoes[j], j + 1

    limites = [0.0] * (len(blocos) + 1)
    marcas = sorted(ancoras)
    for a, b in zip(marcas, marcas[1:]):
        parte, soma = sum(pesos[a:b]), 0
        for i in range(a, b + 1):
            limites[i] = ancoras[a] + (ancoras[b] - ancoras[a]) * soma / parte
            if i < b:
                soma += pesos[i]

    def no_audio(posicao, comeco):
        restante = posicao
        for n, (inicio, fim) in enumerate(trechos):
            tamanho = fim - inicio
            na_borda = abs(restante - tamanho) < 1e-6
            if restante < tamanho - 1e-6 or (na_borda and not comeco) or n == len(trechos) - 1:
                return inicio + min(restante, tamanho)
            restante -= tamanho

    return [(no_audio(limites[i], True), no_audio(limites[i + 1], False))
            for i in range(len(blocos))]
