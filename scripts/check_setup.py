"""Shows what is ready on the computer and how to install what is missing."""
import argparse
import os
import shutil
import sys
from pathlib import Path

import gemini
import libra
import transcriber
import voicestudio

FFMPEG = {
    "win32": "winget install Gyan.FFmpeg",
    "darwin": "brew install ffmpeg",
}.get(sys.platform, "sudo apt install ffmpeg")
VERSOES = "https://github.com/debpalash/VoiceStudio/releases"
CHAVES = "https://elevenlabs.io/app/developers/api-keys"
CHAVES_GOOGLE = "https://aistudio.google.com/apikey"
ESPACO_VOICE_STUDIO = 10    # GB
FECHADO = "installed, but closed. Open the program."


def pasta_do_voice_studio():
    """Só dá para reconhecer a instalação comum do Windows."""
    pasta = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "VoiceStudio"
    return pasta if sys.platform == "win32" and pasta.is_dir() else None


def ver_ffmpeg():
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        return True, "installed"
    return False, f"install it with: {FFMPEG}\nThen open a new conversation so it can be found."


def ver_transcritor():
    if not transcriber.instalado():
        return False, f"install it with: {transcriber.INSTALAR}"
    if not transcriber.modelo_guardado():
        return False, ("the model (about 500 MB) is missing. With the person's approval, use "
                       "--download-model in the first narration.")
    return True, "installed, with the model"


def ver_voice_studio():
    if voicestudio.esta_aberto():
        return True, "open"
    if pasta_do_voice_studio():
        return False, FECHADO
    livre = shutil.disk_usage(Path.home()).free / 1e9
    aviso = ("no response. If it is installed, open the program. If not, download it from "
             f"{VERSOES}\n")
    aviso += f"It can take up 5 to 10 GB; the disk has {livre:.0f} GB free."
    if livre < ESPACO_VOICE_STUDIO:
        aviso += " That is too little: free up space first."
    return False, aviso


def ver_libra():
    if libra.faltando():
        livre = shutil.disk_usage(Path.home()).free / 1e9
        return False, (f"1.7 GB still to download; the disk has {livre:.0f} GB free. With the "
                       "person's approval, run: python scripts/libra.py download")
    return True, "downloaded"


def ver_chave(variavel, endereco):
    # Só diz se existe: a chave nunca é mostrada.
    if os.environ.get(variavel):
        return True, "key set (whether it is valid only shows when it is used)"
    return False, (f"create a key at {endereco} and store it in the {variavel} environment "
                   "variable. Don't paste the key into the chat.")


ITENS = {
    "ffmpeg": ver_ffmpeg,
    "Transcriber (faster-whisper)": ver_transcritor,
    "Libra voices": ver_libra,
    "Gemini key": lambda: ver_chave(gemini.CHAVE, CHAVES_GOOGLE),
    "Voice Studio": ver_voice_studio,
    "ElevenLabs key": lambda: ver_chave("ELEVENLABS_API_KEY", CHAVES),
}
USOS = {
    "libra": ("Narrate with the Libra voices",
              ["ffmpeg", "Transcriber (faster-whisper)", "Libra voices"]),
    "gemini": ("Narrate with Google Gemini", ["ffmpeg", "Gemini key"]),
    "voicestudio": ("Narrate with a default voice or your own voice",
                    ["ffmpeg", "Transcriber (faster-whisper)", "Voice Studio"]),
    "elevenlabs": ("Narrate with ElevenLabs", ["ElevenLabs key"]),
    "captions": ("Captions synced with the audio", ["ffmpeg"]),
}


def montar_relatorio(usos, resultados):
    """Devolve as linhas do relatório e se tudo o que foi pedido está pronto."""
    linhas, tudo = [], True
    for uso in usos:
        titulo, itens = USOS[uso]
        faltam = [item for item in itens if not resultados[item][0]]
        tudo = tudo and not faltam
        so_fechado = faltam and all(resultados[item][1] == FECHADO for item in faltam)
        estado = "READY" if not faltam else "OPEN  " if so_fechado else "MISSING"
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
    parser.add_argument("--for", dest="use", choices=USOS, help="checks only what this use needs")
    args = parser.parse_args()
    usos = [args.use] if args.use else list(USOS)
    precisos = {item for uso in usos for item in USOS[uso][1]}
    resultados = {item: ver() for item, ver in ITENS.items() if item in precisos}
    linhas, tudo = montar_relatorio(usos, resultados)
    print("\n".join(linhas))
    sys.exit(0 if tudo else 1)


if __name__ == "__main__":
    main()
