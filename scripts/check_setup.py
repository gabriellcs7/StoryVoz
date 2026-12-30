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
RELEASES_URL = "https://github.com/debpalash/VoiceStudio/releases"
ELEVENLABS_KEYS_URL = "https://elevenlabs.io/app/developers/api-keys"
GOOGLE_KEYS_URL = "https://aistudio.google.com/apikey"
VOICE_STUDIO_SPACE = 10    # GB
CLOSED = "installed, but closed. Open the program."


def voice_studio_folder():
    """Only the usual Windows installation can be recognized."""
    folder = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "VoiceStudio"
    return folder if sys.platform == "win32" and folder.is_dir() else None


def check_ffmpeg():
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        return True, "installed"
    return False, f"install it with: {FFMPEG}\nThen open a new conversation so it can be found."


def check_transcriber():
    if not transcriber.is_installed():
        return False, f"install it with: {transcriber.INSTALL}"
    if not transcriber.model_is_saved():
        return False, ("the model (about 500 MB) is missing. With the person's approval, use "
                       "--download-model in the first narration.")
    return True, "installed, with the model"


def check_voice_studio():
    if voicestudio.is_open():
        return True, "open"
    if voice_studio_folder():
        return False, CLOSED
    free_space = shutil.disk_usage(Path.home()).free / 1e9
    warning = ("no response. If it is installed, open the program. If not, download it from "
               f"{RELEASES_URL}\n")
    warning += f"It can take up 5 to 10 GB; the disk has {free_space:.0f} GB free."
    if free_space < VOICE_STUDIO_SPACE:
        warning += " That is too little: free up space first."
    return False, warning


def check_libra():
    if libra.missing_files():
        free_space = shutil.disk_usage(Path.home()).free / 1e9
        return False, (f"1.7 GB still to download; the disk has {free_space:.0f} GB free. With the "
                       "person's approval, run: python scripts/libra.py download")
    return True, "downloaded"


def check_key(variable, url):
    # Only says whether it exists: the key is never shown.
    if os.environ.get(variable):
        return True, "key set (whether it is valid only shows when it is used)"
    return False, (f"create a key at {url} and store it in the {variable} environment "
                   "variable. Don't paste the key into the chat.")


ITEMS = {
    "ffmpeg": check_ffmpeg,
    "Transcriber (faster-whisper)": check_transcriber,
    "Libra voices": check_libra,
    "Gemini key": lambda: check_key(gemini.KEY_VARIABLE, GOOGLE_KEYS_URL),
    "Voice Studio": check_voice_studio,
    "ElevenLabs key": lambda: check_key("ELEVENLABS_API_KEY", ELEVENLABS_KEYS_URL),
}
USES = {
    "libra": ("Narrate with the Libra voices",
              ["ffmpeg", "Transcriber (faster-whisper)", "Libra voices"]),
    "gemini": ("Narrate with Google Gemini", ["ffmpeg", "Gemini key"]),
    "voicestudio": ("Narrate with a default voice or your own voice",
                    ["ffmpeg", "Transcriber (faster-whisper)", "Voice Studio"]),
    "elevenlabs": ("Narrate with ElevenLabs", ["ElevenLabs key"]),
    "captions": ("Captions synced with the audio", ["ffmpeg"]),
}


def build_report(uses, results):
    """Returns the lines of the report and whether everything requested is ready."""
    lines, all_ready = [], True
    for use in uses:
        title, items = USES[use]
        missing = [item for item in items if not results[item][0]]
        all_ready = all_ready and not missing
        only_closed = missing and all(results[item][1] == CLOSED for item in missing)
        status = "READY" if not missing else "OPEN  " if only_closed else "MISSING"
        lines.append(f"{status}  {title}"
                     + (f": {', '.join(missing)}" if missing else ""))
    lines.append("")
    for item, (ready, detail) in results.items():
        lines.append(f"[{'x' if ready else ' '}] {item}: " + detail.replace("\n", "\n    "))
    return lines, all_ready


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--for", dest="use", choices=USES, help="checks only what this use needs")
    args = parser.parse_args()
    uses = [args.use] if args.use else list(USES)
    needed = {item for use in uses for item in USES[use][1]}
    results = {item: check_item() for item, check_item in ITEMS.items() if item in needed}
    lines, all_ready = build_report(uses, results)
    print("\n".join(lines))
    sys.exit(0 if all_ready else 1)


if __name__ == "__main__":
    main()
