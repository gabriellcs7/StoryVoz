"""Generates the narration as an MP3 with ElevenLabs, Google Gemini or the local Voice Studio."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import gemini
import pronunciation
import script
import voicestudio
import volume

ELEVENLABS = "https://api.elevenlabs.io"
# Local API of Voice Studio (format compatible with OpenAI's).
VOICESTUDIO = f"{voicestudio.BASE}/v1/audio/speech"
# The one that gave the favorite voices in the Portuguese listening test.
DEFAULT_SEED = 2
# In Gemini, 8,000 characters give about 9 minutes, close to the maximum per request.
LIMITS = {"elevenlabs": 10000, "gemini": 8000, "voicestudio": 4096}


def build_request(text, voice, key=None, tool="elevenlabs",
                  language="pt", seed=None, gender="female", description=None):
    headers = {"Content-Type": "application/json"}
    if tool == "elevenlabs":
        url = (f"{ELEVENLABS}/v1/text-to-speech/{urllib.parse.quote(voice, safe='')}"
               "?output_format=mp3_44100_128")
        body = {"text": text, "model_id": "eleven_multilingual_v2"}
        headers["xi-api-key"] = key
    else:
        url = VOICESTUDIO
        # Without the language, the model picks the accent. 32 steps is the
        # documented quality level (the program's default is 16).
        body = {"model": "tts-1", "input": text, "voice": voice,
                "response_format": "mp3", "language": language, "num_step": 32}
        # Only the default voice is described: a cloned profile already has its own voice.
        if voice == "default":
            body["instruct"] = description or f"{gender}, young adult, moderate pitch"
            if seed is None:
                seed = DEFAULT_SEED
    if seed is not None:
        body["seed"] = seed
    return urllib.request.Request(url, json.dumps(body).encode(), headers, method="POST")


def seeds(count, first=DEFAULT_SEED):
    """The first one is the favorite; the others give other versions."""
    others = [n for n in range(1, count + 1) if n != first]
    return [first] + others[:count - 1]


def output_names(output, count):
    if count == 1:
        return [output]
    base, extension = os.path.splitext(output)
    return [f"{base}-{n}{extension}" for n in range(1, count + 1)]


def download(request):
    with urllib.request.urlopen(request, timeout=300) as response:
        return response.read()


def save_from_gemini(response, output):
    """Converts and adjusts the volume, without losing the recording if the conversion fails."""
    raw = Path(output).with_name(f"{Path(output).stem}-gemini.wav")
    raw.write_bytes(gemini.extract_audio(response))
    try:
        volume.adjust(raw, output)
    except (OSError, ValueError, subprocess.CalledProcessError):
        sys.exit(f"Could not convert the audio, but the recording is in {raw}")
    raw.unlink()


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="script as text (UTF-8)")
    parser.add_argument("--tool", choices=LIMITS, default="elevenlabs")
    parser.add_argument("--voice", default="default",
                        help="ElevenLabs voice_id, Voice Studio profile or Gemini voice: "
                             + ", ".join(gemini.VOICES))
    parser.add_argument("--output", default="narration.mp3")
    parser.add_argument("--language", choices=["pt", "en", "es", "fr", "it"], default="pt",
                        help="script language (used in Voice Studio)")
    parser.add_argument("--description",
                        help=('creates a voice, such as "male, middle-aged, low pitch" (Voice '
                              'Studio only)'))
    parser.add_argument("--style",
                        help='how to speak: "warm and cheerful" (Gemini only)')
    parser.add_argument("--gemini-model", choices=gemini.MODELS, default="flash")
    parser.add_argument("--no-dictionary", action="store_true",
                        help="does not apply the pronunciation dictionary")
    parser.add_argument("--seed", type=int, help="change the number to generate another version")
    voicestudio.add_confirmation(
        parser, "authorizes spending ElevenLabs credits, using Gemini or using Voice Studio")
    parser.add_argument("--variations", type=int, choices=range(1, 6), default=1,
                        help="versions to choose from (Voice Studio only)")
    args = parser.parse_args()
    if args.variations > 1 and args.tool != "voicestudio":
        parser.error("--variations is only for Voice Studio, to avoid spending credits or the "
                     "daily limit")

    if args.tool == "voicestudio" and (args.voice == "default") == (not args.description):
        parser.error("in Voice Studio, use --description or --voice; for the voices that come "
                     "with the skill, use narrate.py")

    text = script.read(args.file)
    if not args.no_dictionary:
        try:
            text = pronunciation.apply(
                text, pronunciation.for_language(pronunciation.load(), args.language))
        except (OSError, ValueError) as error:
            sys.exit(f"Could not read {pronunciation.PATH}: {error}")
    outputs = output_names(args.output, args.variations)
    for output in outputs:
        if os.path.exists(output):
            sys.exit(f"{output} already exists. Choose another name in --output.")
    limit = LIMITS[args.tool]
    if len(text) > limit:
        sys.exit(f"Script too long: the limit is {limit} characters.")
    key = None
    if args.tool == "voicestudio":
        voicestudio.require_confirmation(args.confirm)
    else:
        if args.voice == "default":
            sys.exit("Choose the voice with --voice.")
        if args.tool == "gemini":
            if not shutil.which("ffmpeg"):
                sys.exit("ffmpeg not found.")
            if not args.confirm:
                sys.exit(f"{gemini.NOTICE}\nIf the person agrees, run it again with --confirm.")
        elif not args.confirm:
            sys.exit(f"This will spend credits ({len(text)} characters). Run it again with "
                     "--confirm.")
        variable = gemini.KEY_VARIABLE if args.tool == "gemini" else "ELEVENLABS_API_KEY"
        key = os.environ.get(variable)
        if not key:
            sys.exit(f"Set the {variable} environment variable.")

    if args.variations == 1:
        seed_list = [args.seed]
    else:
        seed_list = seeds(args.variations, DEFAULT_SEED if args.seed is None else args.seed)
    try:
        for output, seed in zip(outputs, seed_list):
            if args.tool == "gemini":
                save_from_gemini(download(gemini.build_request(
                    text, args.voice, key, args.gemini_model, args.style)), output)
            else:
                request = build_request(text, args.voice, key, args.tool,
                                        args.language, seed, description=args.description)
                Path(output).write_bytes(download(request))
            print(f"Narration saved to {output}")
    except urllib.error.HTTPError as error:
        if args.tool == "voicestudio":
            sys.exit(f"Voice Studio refused the request (HTTP {error.code}). Check the voice name.")
        if args.tool == "gemini":
            sys.exit(gemini.explain_error(error.code))
        sys.exit(f"ElevenLabs refused the request (HTTP {error.code}). If the voice is from the "
                 "library, add it to My Voices and check your plan.")
    except OSError as error:    # no connection, dropped connection or timeout
        if args.tool == "voicestudio":
            sys.exit(voicestudio.NO_RESPONSE)
        sys.exit(f"Could not connect: {error}")
    except ValueError as error:
        sys.exit(f"It didn't work: {error}. Try again.")


if __name__ == "__main__":
    main()
