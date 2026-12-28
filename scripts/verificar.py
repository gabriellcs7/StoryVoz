"""Mostra o que já está pronto no computador e como instalar o que falta."""
import argparse
import os
import shutil
import sys
from pathlib import Path

import gemini
import libra
import transcritor
import voicestudio

FFMPEG = {
    "win32": "winget install Gyan.FFmpeg",
    "darwin": "brew install ffmpeg",
}.get(sys.platform, "sudo apt install ffmpeg")
VERSOES = "https://github.com/debpalash/VoiceStudio/releases"
CHAVES = "https://elevenlabs.io/app/developers/api-keys"
CHAVES_GOOGLE = "https://aistudio.google.com/apikey"
ESPACO_VOICE_STUDIO = 10    # GB
FECHADO = "instalado, mas fechado. Abra o programa."


def pasta_do_voice_studio():
    """Só dá para reconhecer a instalação comum do Windows."""
    pasta = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "VoiceStudio"
    return pasta if sys.platform == "win32" and pasta.is_dir() else None


def ver_ffmpeg():
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        return True, "instalado"
    return False, f"instale com: {FFMPEG}\nDepois, abra uma conversa nova para ele ser encontrado."


def ver_transcritor():
    if not transcritor.instalado():
        return False, f"instale com: {transcritor.INSTALAR}"
    if not transcritor.modelo_guardado():
        return False, ("falta o modelo de cerca de 500 MB. Com o aval da pessoa, use "
                       "--baixar-modelo na primeira narração.")
    return True, "instalado, com o modelo"


def ver_voice_studio():
    if voicestudio.esta_aberto():
        return True, "aberto"
    if pasta_do_voice_studio():
        return False, FECHADO
    livre = shutil.disk_usage(Path.home()).free / 1e9
    aviso = f"não respondeu. Se já instalou, abra o programa. Se não, baixe em {VERSOES}\n"
    aviso += f"Ele pode ocupar de 5 a 10 GB; o disco tem {livre:.0f} GB livres."
    if livre < ESPACO_VOICE_STUDIO:
        aviso += " É pouco: libere espaço antes."
    return False, aviso


def ver_libra():
    if libra.faltando():
        livre = shutil.disk_usage(Path.home()).free / 1e9
        return False, (f"falta baixar 1,7 GB; o disco tem {livre:.0f} GB livres. Com o aval da "
                       "pessoa, rode: python scripts/libra.py baixar")
    return True, "baixada"


def ver_chave(variavel, endereco):
    # Só diz se existe: a chave nunca é mostrada.
    if os.environ.get(variavel):
        return True, "chave configurada (a validade só aparece no uso)"
    return False, (f"crie uma chave em {endereco} e guarde na variável de ambiente "
                   f"{variavel}. Não cole a chave na conversa.")


ITENS = {
    "ffmpeg": ver_ffmpeg,
    "Transcritor (faster-whisper)": ver_transcritor,
    "Vozes da Libra": ver_libra,
    "Chave do Gemini": lambda: ver_chave(gemini.CHAVE, CHAVES_GOOGLE),
    "Voice Studio": ver_voice_studio,
    "Chave da ElevenLabs": lambda: ver_chave("ELEVENLABS_API_KEY", CHAVES),
}
USOS = {
    "libra": ("Narrar com as vozes da Libra",
              ["ffmpeg", "Transcritor (faster-whisper)", "Vozes da Libra"]),
    "gemini": ("Narrar com o Google Gemini", ["ffmpeg", "Chave do Gemini"]),
    "voicestudio": ("Narrar com a voz padrão ou a própria voz",
                    ["ffmpeg", "Transcritor (faster-whisper)", "Voice Studio"]),
    "elevenlabs": ("Narrar com a ElevenLabs", ["Chave da ElevenLabs"]),
    "legendas": ("Legendas sincronizadas com o áudio", ["ffmpeg"]),
}


def montar_relatorio(usos, resultados):
    """Devolve as linhas do relatório e se tudo o que foi pedido está pronto."""
    linhas, tudo = [], True
    for uso in usos:
        titulo, itens = USOS[uso]
        faltam = [item for item in itens if not resultados[item][0]]
        tudo = tudo and not faltam
        so_fechado = faltam and all(resultados[item][1] == FECHADO for item in faltam)
        estado = "PRONTO" if not faltam else "ABRIR " if so_fechado else "FALTA "
        linhas.append(f"{estado}  {titulo}"
                      + (f": {', '.join(faltam)}" if faltam else ""))
    linhas.append("")
    for item, (pronto, detalhe) in resultados.items():
        linhas.append(f"[{'x' if pronto else ' '}] {item}: " + detalhe.replace("\n", "\n    "))
    return linhas, tudo


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--para", choices=USOS, help="verifica só o necessário para esse uso")
    args = parser.parse_args()
    usos = [args.para] if args.para else list(USOS)
    precisos = {item for uso in usos for item in USOS[uso][1]}
    resultados = {item: ver() for item, ver in ITENS.items() if item in precisos}
    linhas, tudo = montar_relatorio(usos, resultados)
    print("\n".join(linhas))
    sys.exit(0 if tudo else 1)


if __name__ == "__main__":
    main()
