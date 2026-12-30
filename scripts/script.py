"""Leitura do roteiro, com mensagens claras quando algo dá errado."""
import re
import sys

from lingua import tr

MARCA = re.compile(r"\[(?:(\d+):)?(\d+):(\d{2}(?:[.,]\d+)?)\]\s*")


def decodificar(bruto):
    """Aceita UTF-8 e também o que o Bloco de Notas e o PowerShell podem salvar."""
    if bruto.startswith((b"\xff\xfe", b"\xfe\xff")):
        return bruto.decode("utf-16")
    try:
        return bruto.decode("utf-8-sig")
    except UnicodeDecodeError:
        return bruto.decode("cp1252", errors="replace")


def separar_tempos(texto):
    """Tira marcas como [0:03] do começo das linhas. Devolve (texto, segundos).

    Sem marcas, os segundos vêm como None. Com elas, cada linha é a fala de uma cena.
    """
    linhas = [linha.strip() for linha in texto.splitlines() if linha.strip()]
    marcas = [MARCA.match(linha) for linha in linhas]
    if not any(marcas):
        return texto, None
    tempos, falas = [], []
    for numero, (linha, marca) in enumerate(zip(linhas, marcas), 1):
        fala = linha[marca.end():] if marca else ""
        if not fala:
            raise ValueError(tr("a linha {numero} precisa de um tempo e uma fala, como: [0:03] Olá.", numero=numero))
        horas, minutos, segundos = marca.groups()
        tempo = int(horas or 0) * 3600 + int(minutos) * 60 + float(segundos.replace(",", "."))
        if tempos and tempo <= tempos[-1]:
            raise ValueError(tr("o tempo da linha {numero} deve vir depois do anterior",
                                numero=numero))
        tempos.append(tempo)
        falas.append(fala)
    return "\n".join(falas), tempos


def ler_com_tempos(caminho):
    try:
        with open(caminho, "rb") as arquivo:
            texto = decodificar(arquivo.read()).strip()
    except OSError:
        sys.exit(tr("Não consegui abrir o arquivo {caminho}.", caminho=caminho))
    if not texto:
        sys.exit(tr("O roteiro está vazio."))
    try:
        return separar_tempos(texto)
    except ValueError as erro:
        sys.exit(tr("No roteiro, {erro}.", erro=erro))


def ler(caminho):
    return ler_com_tempos(caminho)[0]
