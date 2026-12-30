"""Sets a narration to the volume used as a reference on social media (-14 LUFS)."""
import argparse
import json
import os
import re
import subprocess
import sys

TARGET = -14.0
MAX_BOOST = 3.0    # dB beyond the simple gain; more than this flattens the voice


def parse_loudness(output):
    """Reads the JSON block that ffmpeg's loudnorm filter writes at the end."""
    blocks = re.findall(r"\{[^{}]*\}", output)
    if not blocks:
        raise ValueError("ffmpeg did not return the volume measurements")
    volume = float(json.loads(blocks[-1])["input_i"])
    if volume == float("-inf"):
        raise ValueError("the audio is silent")
    return volume


def build_filter(gain):
    """Raises the volume and limits only the peaks, to avoid clipping."""
    return (f"volume={gain:.2f}dB,aresample=192000,"
            "alimiter=limit=0.84:level=disabled,aresample=44100")


def measure(source, audio_filter="anull"):
    """Volume in LUFS that the audio has, or would have after the filter."""
    output = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(source),
         "-af", f"{audio_filter},loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, encoding="utf-8", errors="replace", check=True)
    return parse_loudness(output.stderr)


def adjust(source, output):
    """Takes the audio to the target. Returns the volume before and after, in LUFS."""
    before = measure(source)
    gain = simple_gain = TARGET - before
    after = measure(source, build_filter(gain))
    for _ in range(2):    # limiting the peaks takes away some volume; this makes up for it
        if abs(TARGET - after) < 0.3:
            break
        gain = min(gain + TARGET - after, simple_gain + MAX_BOOST)
        after = measure(source, build_filter(gain))
    quality = [] if str(output).lower().endswith(".wav") else ["-b:a", "192k"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(source),
                    "-af", build_filter(gain), *quality, str(output)], check=True)
    return before, after


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if not os.path.isfile(args.audio):
        sys.exit("Audio not found.")
    if os.path.exists(args.output):
        sys.exit(f"{args.output} already exists. Choose another name in --output.")
    try:
        before, after = adjust(args.audio, args.output)
    except FileNotFoundError:
        sys.exit("ffmpeg not found.")
    except (subprocess.CalledProcessError, ValueError) as error:
        sys.exit(f"Could not adjust the volume: {error}")
    print(f"Volume adjusted from {before:.1f} to {after:.1f} LUFS in {args.output}")


if __name__ == "__main__":
    main()
