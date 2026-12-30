"""Vozes da Libra: gratuitas, sem chave e sem limite, no próprio computador.

Sem nenhuma opção, lista as vozes. `baixar` traz o modelo (1,7 GB), uma vez só.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

import estimar_duracao
from lingua import atual, tr

VOZES = Path(__file__).resolve().parents[1] / "vozes" / "libra"
# Fica na pasta da pessoa, fora da skill e fora do repositório.
PASTA = Path.home() / ".storyvoz" / "libra"
# Versões fixas: o que se baixa é exatamente o que foi testado.
MODELO = ("https://huggingface.co/Ekam/Libra-TTS/resolve/"
          "a29b9e64155bffd08966f180502ca412cb358c92/")
PROGRAMA = ("https://raw.githubusercontent.com/ekambrar100/Libra-TTS/"
            "b5db690a9158d5e83e5f61b359682842f382c0d5/")
ARQUIVOS = json.loads((VOZES / "arquivos.json").read_text(encoding="utf-8"))
FALTA = (tr("As vozes da Libra ainda não estão neste computador. Elas ocupam 1,7 GB. "
            "Se a pessoa concordar, rode: python scripts/libra.py baixar"))


def carregar_vozes():
    return json.loads((VOZES / "vozes.json").read_text(encoding="utf-8"))


def faltando(pasta=None):
    """Nomes dos arquivos que ainda não estão completos."""
    pasta = pasta or PASTA
    return [nome for nome, dados in ARQUIVOS.items()
            if not (pasta / nome).is_file()
            or (pasta / nome).stat().st_size != dados["tamanho"]]


def baixar_arquivo(nome, dados, pasta):
    """Continua de onde parou e só aceita o arquivo se ele for o esperado."""
    destino, parcial = pasta / nome, pasta / f"{nome}.parcial"
    destino.parent.mkdir(parents=True, exist_ok=True)
    ja_tem = parcial.stat().st_size if parcial.exists() else 0
    if ja_tem < dados["tamanho"]:
        origem = PROGRAMA if nome.startswith("libra_tts/") else MODELO
        pedido = urllib.request.Request(origem + nome, headers={"Range": f"bytes={ja_tem}-"}
                                        if ja_tem else {})
        with urllib.request.urlopen(pedido, timeout=60) as resposta:
            with open(parcial, "ab" if resposta.status == 206 else "wb") as arquivo:
                shutil.copyfileobj(resposta, arquivo, 1 << 20)
    with open(parcial, "rb") as arquivo:
        resumo = hashlib.sha256()
        for bloco in iter(lambda: arquivo.read(1 << 20), b""):
            resumo.update(bloco)
    if resumo.hexdigest() != dados["sha256"]:
        parcial.unlink()
        raise ValueError(tr("{nome} chegou diferente do esperado e foi descartado", nome=nome))
    parcial.replace(destino)


def baixar():
    pendentes = faltando()
    if not pendentes:
        print(tr("As vozes da Libra já estão neste computador."))
        return
    PASTA.mkdir(parents=True, exist_ok=True)
    total = sum(ARQUIVOS[nome]["tamanho"] for nome in pendentes)
    if shutil.disk_usage(PASTA).free < total + 1e9:
        sys.exit(tr("Falta espaço no disco: são {v1:.1f} GB, mais uma folga de 1 GB.",
                    v1=total / 1e9))
    for vez, nome in enumerate(pendentes, 1):
        print(tr("[{vez} de {total}] {nome}", vez=vez, total=len(pendentes), nome=nome),
              f"({ARQUIVOS[nome]['tamanho'] / 1e6:.0f} MB)", flush=True)
        try:
            baixar_arquivo(nome, ARQUIVOS[nome], PASTA)
        except (OSError, ValueError) as erro:
            sys.exit(tr("O download parou: {erro}. Rode o mesmo comando para continuar.",
                        erro=erro))
    print(tr("Pronto. As vozes estão em {PASTA}", PASTA=PASTA))


def velocidade(ritmo):
    return round(estimar_duracao.RITMOS[ritmo] / estimar_duracao.RITMOS["normal"], 2)


def carregar_narrador():
    """Devolve uma função que grava um texto em um arquivo WAV."""
    if faltando():
        sys.exit(FALTA)
    sys.path.insert(0, str(PASTA))
    from libra_tts import LibraTTS

    # Até 4 núcleos: usar todos deixou a gravação mais lenta no teste.
    modelo = LibraTTS(str(PASTA), backend="onnx", threads=min(4, os.cpu_count() or 4))

    def gravar(destino, texto, voz, idioma, semente, ritmo="normal"):
        audio = modelo.synthesize(texto, voice=voz, lang=idioma, seed=semente)
        amostras = (audio.clip(-1, 1) * 32767).astype("<i2")
        with wave.open(str(destino), "wb") as arquivo:
            arquivo.setparams((1, 2, modelo.sample_rate, 0, "NONE", ""))
            arquivo.writeframes(amostras.tobytes())
        if ritmo != "normal":    # muda a velocidade sem mudar o tom da voz
            original = destino.with_name(f"{destino.stem}-original.wav")
            destino.replace(original)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(original), "-filter:a",
                            f"atempo={velocidade(ritmo)}", str(destino)], check=True)
            original.unlink()

    return gravar


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    parser.add_argument("acao", nargs="?", choices=["listar", "baixar"], default="listar")
    if parser.parse_args().acao == "baixar":
        baixar()
        return
    for nome, voz in carregar_vozes().items():
        genero = tr("feminina") if voz["genero"] == "female" else tr("masculina")
        print(f"{nome} ({genero}, {tr(voz['combina'])}): {VOZES / f'{nome}-{atual()}.mp3'}")
    print(FALTA if faltando() else tr("Prontas para usar neste computador."))


if __name__ == "__main__":
    main()
