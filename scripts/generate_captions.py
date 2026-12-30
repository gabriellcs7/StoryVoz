"""Creates .srt captions from a script."""
import argparse
import re
import subprocess
import sys

import script
import sync
from estimate_duration import PACES, estimate


def split_blocks(text, max_words=6):
    """Short blocks, without joining different phrases."""
    blocks = []
    for phrase in re.split(r"(?<=[.!?…])\s+", text.strip()):
        words = phrase.split()
        if not words:
            continue
        # Blocks of similar size, so no word is left alone.
        count = -(-len(words) // max_words)
        size, remainder = divmod(len(words), count)
        start = 0
        for i in range(count):
            end = start + size + (1 if i < remainder else 0)
            blocks.append(" ".join(words[start:end]))
            start = end
    return blocks


def format_time(seconds):
    ms = round(seconds * 1000)
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    seconds, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{ms:03}"


def build_srt(text, duration, max_words=6):
    """Spreads the duration according to the number of words in each block."""
    blocks = split_blocks(text, max_words)
    total = sum(len(block.split()) for block in blocks)
    parts, words_before = [], 0
    for number, block in enumerate(blocks, 1):
        start = duration * words_before / total
        words_before += len(block.split())
        end = duration * words_before / total
        parts.append(f"{number}\n{format_time(start)} --> {format_time(end)}\n{block}\n")
    return "\n".join(parts)


def srt_from_times(blocks, intervals):
    return "\n".join(
        f"{n}\n{format_time(start)} --> {format_time(end)}\n{block}\n"
        for n, (block, (start, end)) in enumerate(zip(blocks, intervals), 1)
    )


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="script as text (UTF-8)")
    parser.add_argument("--duration", type=float, help="audio duration in seconds")
    parser.add_argument("--audio", help="finished narration, to sync with (uses ffmpeg)")
    parser.add_argument("--pace", choices=PACES, default="normal", help="used without --duration")
    parser.add_argument("--max-words", type=int, default=6)
    parser.add_argument("--output", default="captions.srt")
    args = parser.parse_args()
    if args.max_words < 1 or (args.duration is not None and args.duration <= 0):
        parser.error("--max-words and --duration must be greater than zero")

    text = script.read(args.file)
    if args.audio:
        try:
            duration, pauses = sync.analyze(args.audio)
        except FileNotFoundError:
            sys.exit("ffmpeg not found. Install it or use --duration.")
        except (subprocess.CalledProcessError, ValueError):
            sys.exit("Could not read the audio.")
        blocks = split_blocks(text, args.max_words)
        intervals = sync.times(blocks, duration, pauses)
        if not intervals:
            sys.exit("No speech was found in the audio.")
        with open(args.output, "w", encoding="utf-8") as file:
            file.write(srt_from_times(blocks, intervals))
        print(f"Synced captions saved to {args.output}")
        return
    duration = args.duration or estimate(text, args.pace)[1] or 1
    with open(args.output, "w", encoding="utf-8") as file:
        file.write(build_srt(text, duration, args.max_words))
    print(f"Captions saved to {args.output}")


if __name__ == "__main__":
    main()
