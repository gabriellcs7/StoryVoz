"""Mostra o que já está pronto no computador e como instalar o que falta."""
import argparse
import os
import shutil
import sys
from pathlib import Path

import gemini
import libra
import transcriber
import voicestudio
from lingua import tr

FFMPEG = {
    "win32": "winget install Gyan.FFmpeg",
    "darwin": "brew install ffmpeg",
}.get(sys.platform, "sudo apt install ffmpeg")
VERSOES = "https://github.com/debpalash/VoiceStudio/releases"
CHAVES = "https://elevenlabs.io/app/developers/api-keys"
CHAVES_GOOGLE = "https://aistudio.google.com/apikey"
ESPACO_VOICE_STUDIO = 10    # GB
FECHADO = tr("instalado, mas fechado. Abra o programa.")


def pasta_do_voice_studio():
    """Só dá para reconhecer a instalação comum do Windows."""
    pasta = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "VoiceStudio"
    return pasta if sys.platform == "win32" and pasta.is_dir() else None


def ver_ffmpeg():
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        return True, tr("instalado")
    return False, tr("instale com: {FFMPEG}\nDepois, abra uma conversa nova para ele ser "
                     "encontrado.", FFMPEG=FFMPEG)


def ver_transcritor():
    if not transcriber.instalado():
        return False, tr("instale com: {instalar}", instalar=transcriber.INSTALAR)
    if not transcriber.modelo_guardado():
        return False, (tr("falta o modelo de cerca de 500 MB. Com o aval da pessoa, use "
                          "--download-model na primeira narração."))
    return True, tr("instalado, com o modelo")


def ver_voice_studio():
    if voicestudio.esta_aberto():
        return True, tr("aberto")
    if pasta_do_voice_studio():
        return False, FECHADO
    livre = shutil.disk_usage(Path.home()).free / 1e9
    aviso = tr("não respondeu. Se já instalou, abra o programa. Se não, baixe em {VERSOES}\n",
               VERSOES=VERSOES)
    aviso += tr("Ele pode ocupar de 5 a 10 GB; o disco tem {livre:.0f} GB livres.", livre=livre)
    if livre < ESPACO_VOICE_STUDIO:
        aviso += tr(" É pouco: libere espaço antes.")
    return False, aviso


def ver_libra():
    if libra.faltando():
        livre = shutil.disk_usage(Path.home()).free / 1e9
        return False, (tr("falta baixar 1,7 GB; o disco tem {livre:.0f} GB livres. Com o aval da "
                          "pessoa, rode: python scripts/libra.py baixar", livre=livre))
    return True, tr("baixada")


def ver_chave(variavel, endereco):
    # Só diz se existe: a chave nunca é mostrada.
    if os.environ.get(variavel):
        return True, tr("chave configurada (a validade só aparece no uso)")
    return False, (tr("crie uma chave em {endereco} e guarde na variável de ambiente {variavel}. "
                      "Não cole a chave na conversa.", endereco=endereco, variavel=variavel))


ITENS = {
    "ffmpeg": ver_ffmpeg,
    tr("Transcritor (faster-whisper)"): ver_transcritor,
    tr("Vozes da Libra"): ver_libra,
    tr("Chave do Gemini"): lambda: ver_chave(gemini.CHAVE, CHAVES_GOOGLE),
    "Voice Studio": ver_voice_studio,
    tr("Chave da ElevenLabs"): lambda: ver_chave("ELEVENLABS_API_KEY", CHAVES),
}
USOS = {
    "libra": (tr("Narrar com as vozes da Libra"),
              ["ffmpeg", tr("Transcritor (faster-whisper)"), tr("Vozes da Libra")]),
    "gemini": (tr("Narrar com o Google Gemini"), ["ffmpeg", tr("Chave do Gemini")]),
    "voicestudio": (tr("Narrar com a voz padrão ou a própria voz"),
                    ["ffmpeg", tr("Transcritor (faster-whisper)"), "Voice Studio"]),
    "elevenlabs": (tr("Narrar com a ElevenLabs"), [tr("Chave da ElevenLabs")]),
    "legendas": (tr("Legendas sincronizadas com o áudio"), ["ffmpeg"]),
}


def montar_relatorio(usos, resultados):
    """Devolve as linhas do relatório e se tudo o que foi pedido está pronto."""
    linhas, tudo = [], True
    for uso in usos:
        titulo, itens = USOS[uso]
        faltam = [item for item in itens if not resultados[item][0]]
        tudo = tudo and not faltam
        so_fechado = faltam and all(resultados[item][1] == FECHADO for item in faltam)
        estado = tr("PRONTO") if not faltam else tr("ABRIR ") if so_fechado else tr("FALTA ")
        linhas.append(f"{estado}  {titulo}"
                      + (f": {', '.join(faltam)}" if faltam else ""))
    linhas.append("")
    for item, (pronto, detalhe) in resultados.items():
        linhas.append(f"[{'x' if pronto else ' '}] {item}: " + detalhe.replace("\n", "\n    "))
    return linhas, tudo


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=tr(__doc__))
    parser.add_argument("--for", dest="use", choices=USOS, help=tr("verifica só o necessário para esse uso"))
    args = parser.parse_args()
    usos = [args.use] if args.use else list(USOS)
    precisos = {item for uso in usos for item in USOS[uso][1]}
    resultados = {item: ver() for item, ver in ITENS.items() if item in precisos}
    linhas, tudo = montar_relatorio(usos, resultados)
    print("\n".join(linhas))
    sys.exit(0 if tudo else 1)


if __name__ == "__main__":
    main()
