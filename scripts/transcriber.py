"""Transcreve os áudios com o faster-whisper, para conferir a narração."""
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

from lingua import tr

MODELO = "small"
INSTALAR = "pip install faster-whisper"


def comando_uv():
    """O uv roda com o faster-whisper que já estiver guardado, sem baixar nada."""
    uv = shutil.which("uv")
    if not uv:
        return None
    base = [uv, "run", "--no-project", "--offline", "--python", "3.12",
            "--with", "faster-whisper", "python"]
    teste = subprocess.run(base + ["-c", "import faster_whisper"], capture_output=True)
    return base if teste.returncode == 0 else None


def instalado():
    return importlib.util.find_spec("faster_whisper") is not None or comando_uv() is not None


def modelo_guardado(modelo=MODELO):
    """Procura o modelo onde a biblioteca o guarda, sem carregar nada."""
    casa = Path(os.environ.get("HF_HOME") or Path.home() / ".cache" / "huggingface")
    pasta = Path(os.environ.get("HF_HUB_CACHE") or casa / "hub")
    return any(pasta.glob(f"models--*--faster-whisper-{modelo}/snapshots/*/model.bin"))


def carregar_ouvinte(modelo, baixar):
    """Devolve uma função que transcreve um arquivo em (texto, início, fim, confiança)."""
    if importlib.util.find_spec("faster_whisper") is None:
        base = None if os.environ.get("STORYVOZ_UV") else comando_uv()
        if base:
            os.environ["STORYVOZ_UV"] = "1"
            sys.exit(subprocess.run(base + sys.argv).returncode)
        sys.exit(tr("Para conferir, instale o transcritor: {INSTALAR}", INSTALAR=INSTALAR))

    import numpy
    from faster_whisper import WhisperModel

    if not shutil.which("ffmpeg"):
        sys.exit(tr("A conferência precisa do ffmpeg."))

    try:
        whisper = WhisperModel(modelo, device="cpu", compute_type="int8",
                               local_files_only=not baixar)
    except Exception as erro:  # a biblioteca usa vários tipos de erro aqui
        sys.exit(tr("Não carreguei o modelo de transcrição ({erro}). Com o aval da pessoa, use "
                    "--download-model (cerca de 500 MB).", erro=erro))

    def ouvir(arquivo, idioma):
        # O ffmpeg decodifica: algumas versões da biblioteca não abrem o arquivo.
        bruto = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(arquivo), "-ac", "1", "-ar", "16000",
             "-f", "f32le", "-"], capture_output=True, check=True).stdout
        # Um pouco de silêncio nas pontas evita perder a primeira e a última palavra.
        audio = numpy.pad(numpy.frombuffer(bruto, "float32"), (4800, 8000))
        trechos, _ = whisper.transcribe(audio, language=idioma, word_timestamps=True,
                                        condition_on_previous_text=False)
        return [(p.word, p.start, p.end, p.probability) for t in trechos for p in t.words]

    return ouvir
