"""Libra voices: free, no key and no limit, on your own computer.

Without options, it lists the voices. `download` gets the model (1.7 GB), only once.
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

import estimate_duration

VOICES = Path(__file__).resolve().parents[1] / "voices" / "libra"
# Kept in the person's folder, outside the skill and the repository.
FOLDER = Path.home() / ".storyvoz" / "libra"
# Fixed versions: what is downloaded is exactly what was tested.
MODEL = ("https://huggingface.co/Ekam/Libra-TTS/resolve/"
         "a29b9e64155bffd08966f180502ca412cb358c92/")
PROGRAM = ("https://raw.githubusercontent.com/ekambrar100/Libra-TTS/"
           "b5db690a9158d5e83e5f61b359682842f382c0d5/")
FILES = json.loads((VOICES / "files.json").read_text(encoding="utf-8"))
NOT_DOWNLOADED = ("The Libra voices are not on this computer yet. They take up 1.7 GB. If the person "
                  "agrees, run: python scripts/libra.py download")


def load_voices():
    return json.loads((VOICES / "voices.json").read_text(encoding="utf-8"))


def missing_files(folder=None):
    """Names of the files that are not complete yet."""
    folder = folder or FOLDER
    return [name for name, data in FILES.items()
            if not (folder / name).is_file()
            or (folder / name).stat().st_size != data["size"]]


def download_file(name, data, folder):
    """Continues where it stopped and only accepts the file if it is the expected one."""
    destination, partial = folder / name, folder / f"{name}.partial"
    destination.parent.mkdir(parents=True, exist_ok=True)
    already_have = partial.stat().st_size if partial.exists() else 0
    if already_have < data["size"]:
        source = PROGRAM if name.startswith("libra_tts/") else MODEL
        request = urllib.request.Request(source + name, headers={"Range": f"bytes={already_have}-"}
                                         if already_have else {})
        with urllib.request.urlopen(request, timeout=60) as response:
            with open(partial, "ab" if response.status == 206 else "wb") as file:
                shutil.copyfileobj(response, file, 1 << 20)
    with open(partial, "rb") as file:
        digest = hashlib.sha256()
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    if digest.hexdigest() != data["sha256"]:
        partial.unlink()
        raise ValueError(f"{name} arrived different from what was expected and was discarded")
    partial.replace(destination)


def download():
    pending = missing_files()
    if not pending:
        print("The Libra voices are already on this computer.")
        return
    FOLDER.mkdir(parents=True, exist_ok=True)
    total = sum(FILES[name]["size"] for name in pending)
    if shutil.disk_usage(FOLDER).free < total + 1e9:
        sys.exit(f"Not enough disk space: it needs {total / 1e9:.1f} GB, plus 1 GB to spare.")
    for position, name in enumerate(pending, 1):
        print(f"[{position} of {len(pending)}] {name}",
              f"({FILES[name]['size'] / 1e6:.0f} MB)", flush=True)
        try:
            download_file(name, FILES[name], FOLDER)
        except (OSError, ValueError) as error:
            sys.exit(f"The download stopped: {error}. Run the same command to continue.")
    print(f"Done. The voices are in {FOLDER}")


def speed(pace):
    return round(estimate_duration.PACES[pace] / estimate_duration.PACES["normal"], 2)


def simultaneous():
    """How many recordings to make at once: a single one leaves most of the processor idle."""
    return max(1, min(2, (os.cpu_count() or 1) // 4))


def load_narrator():
    """Returns a function that records a text to a WAV file."""
    if missing_files():
        sys.exit(NOT_DOWNLOADED)
    sys.path.insert(0, str(FOLDER))
    from libra_tts import LibraTTS

    # Few cores for each recording: two at once took about 20% less time than one with four cores,
    # and a third one made no difference.
    threads = 2 if simultaneous() > 1 else min(4, os.cpu_count() or 4)
    model = LibraTTS(str(FOLDER), backend="onnx", threads=threads)

    def record(destination, text, voice, language, seed, pace="normal"):
        audio = model.synthesize(text, voice=voice, lang=language, seed=seed)
        samples = (audio.clip(-1, 1) * 32767).astype("<i2")
        with wave.open(str(destination), "wb") as file:
            file.setparams((1, 2, model.sample_rate, 0, "NONE", ""))
            file.writeframes(samples.tobytes())
        if pace != "normal":    # changes the speed without changing the pitch of the voice
            original = destination.with_name(f"{destination.stem}-original.wav")
            destination.replace(original)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(original), "-filter:a",
                            f"atempo={speed(pace)}", str(destination)], check=True)
            original.unlink()

    return record


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", choices=["list", "download"], default="list")
    if parser.parse_args().action == "download":
        download()
        return
    for name, voice in load_voices().items():
        gender = "female" if voice["gender"] == "female" else "male"
        print(f"{name} ({gender}, {voice['tone']}): {VOICES / name}-en.mp3 "
              f"(Portuguese: {name}-pt.mp3)")
    print(NOT_DOWNLOADED if missing_files() else "Ready to use on this computer.")


if __name__ == "__main__":
    main()
