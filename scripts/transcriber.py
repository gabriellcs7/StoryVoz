"""Transcribes the audio files with faster-whisper, to check the narration."""
import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

MODEL = "small"
INSTALL = "pip install faster-whisper"


def uv_command():
    """uv runs with the faster-whisper that is already stored, without downloading anything."""
    uv = shutil.which("uv")
    if not uv:
        return None
    base = [uv, "run", "--no-project", "--offline", "--python", "3.12",
            "--with", "faster-whisper", "python"]
    probe = subprocess.run(base + ["-c", "import faster_whisper"], capture_output=True)
    return base if probe.returncode == 0 else None


def is_installed():
    return importlib.util.find_spec("faster_whisper") is not None or uv_command() is not None


def model_is_saved(model=MODEL):
    """Looks for the model where the library stores it, without loading anything."""
    home = Path(os.environ.get("HF_HOME") or Path.home() / ".cache" / "huggingface")
    folder = Path(os.environ.get("HF_HUB_CACHE") or home / "hub")
    return any(folder.glob(f"models--*--faster-whisper-{model}/snapshots/*/model.bin"))


def load_listener(model, download):
    """Returns a function that transcribes a file into (text, start, end, confidence)."""
    if importlib.util.find_spec("faster_whisper") is None:
        base = None if os.environ.get("STORYVOZ_UV") else uv_command()
        if base:
            os.environ["STORYVOZ_UV"] = "1"
            sys.exit(subprocess.run(base + sys.argv).returncode)
        sys.exit(f"To check the narration, install the transcriber: {INSTALL}")

    import numpy
    from faster_whisper import WhisperModel

    if not shutil.which("ffmpeg"):
        sys.exit("The check needs ffmpeg.")

    try:
        whisper = WhisperModel(model, device="cpu", compute_type="int8",
                               local_files_only=not download)
    except Exception as error:  # the library uses several error types here
        sys.exit(f"The transcription model did not load ({error}). With the person's approval, use "
                 "--download-model (about 500 MB).")

    def listen(file, language):
        # ffmpeg does the decoding: some versions of the library can't open the file.
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(file), "-ac", "1", "-ar", "16000",
             "-f", "f32le", "-"], capture_output=True, check=True).stdout
        # A little silence at both ends avoids losing the first and last words.
        audio = numpy.pad(numpy.frombuffer(raw, "float32"), (4800, 8000))
        segments, _ = whisper.transcribe(audio, language=language, word_timestamps=True,
                                         condition_on_previous_text=False)
        return [(p.word, p.start, p.end, p.probability) for t in segments for p in t.words]

    return listen
