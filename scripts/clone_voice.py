"""Creates a Voice Studio profile from a voice recording."""
import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path

import voicestudio

PROFILES_URL = f"{voicestudio.BASE}/profiles"
LANGUAGES = {"pt": "Portuguese", "en": "English", "es": "Spanish",
             "fr": "French", "it": "Italian"}
EXTENSIONS = {".wav", ".mp3", ".m4a", ".flac", ".ogg"}
READING_TEXT_PT = (
    "Oi, esta é a minha voz de verdade. Gosto de falar com calma e clareza. "
    "Hoje quero contar uma novidade: preparei um roteiro curto para o meu vídeo. "
    "Repare no ritmo, respire fundo e vamos gravar. "
    "Que bom ter você aqui até o final!"
)
READING_TEXT_EN = (
    "Hi, this is my real voice. I like to speak calmly and clearly. "
    "Today I have some news: I wrote a short script for my video. "
    "Notice the rhythm, take a deep breath, and let's record. "
    "It's great to have you here until the end!"
)

READING_TEXTS = {"pt": READING_TEXT_PT, "en": READING_TEXT_EN}


def duration(path):
    """Seconds of the recording, or None when it can't be measured."""
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path)) as audio:
                return audio.getnframes() / audio.getframerate()
        except (wave.Error, EOFError):
            pass
    try:    # m4a from Sound Recorder, mp3 and others: only with ffprobe installed
        output = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
        return float(output.stdout)
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None


def recording_problem(path):
    """Returns what prevents the use of the recording, or None."""
    path = Path(path)
    if not path.is_file():
        return "Recording not found."
    if path.suffix.lower() not in EXTENSIONS:
        return "Use a wav, mp3, m4a, flac or ogg file."
    seconds = duration(path)
    if seconds is not None and not 5 <= seconds <= 20:
        return f"The recording is {seconds:.0f}s long; record 10 to 20 seconds."
    return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", help="10 to 20 seconds of audio with only the voice")
    parser.add_argument("--name", default="My Voice")
    parser.add_argument("--text", default=None,
                        help="what is said in the recording (default: the text in the guide)")
    parser.add_argument("--language", choices=LANGUAGES, default="pt")
    parser.add_argument("--authorized", action="store_true",
                        help="confirms that the voice is yours or that its owner authorized it")
    voicestudio.add_confirmation(parser)
    args = parser.parse_args()
    voicestudio.require_confirmation(args.confirm)

    if not args.authorized:
        sys.exit("Cloning requires authorization. Confirm whose voice it is and use --authorized.")
    problem = recording_problem(args.recording)
    if problem:
        sys.exit(problem)

    try:
        with urllib.request.urlopen(PROFILES_URL, timeout=30) as response:
            names = {profile["name"].lower() for profile in json.load(response)}
        if args.name.lower() in names:
            sys.exit(f'A profile named "{args.name}" already exists. Choose another name with '
                     '--name.')
        body, headers = voicestudio.build_form(
            {"name": args.name,
             "ref_text": args.text or READING_TEXTS.get(args.language, READING_TEXT_PT),
             "language": LANGUAGES[args.language]},
            Path(args.recording),
        )
        request = urllib.request.Request(PROFILES_URL, body, headers, method="POST")
        with urllib.request.urlopen(request, timeout=300) as response:
            response.read()
    except urllib.error.HTTPError as error:
        sys.exit(f"Voice Studio refused the recording (HTTP {error.code}).")
    except OSError:
        sys.exit(voicestudio.NO_RESPONSE)

    print(f'Profile "{args.name}" created. Use --voice "{args.name}" in narrate.py.')


if __name__ == "__main__":
    main()
