"""Estimates how long the narration of a script will take."""
import argparse
import re
import sys

import check
import script

# Words per minute: approximate values, they vary with the voice.
PACES = {"slow": 130, "normal": 150, "fast": 170}


def estimate(text, pace="normal"):
    words = len(text.split())
    seconds = round(words * 60 / PACES[pace])
    return words, seconds


def adjustment_for_target(words, target, pace="normal"):
    """Words to add (positive) or cut (negative)."""
    return round(target * PACES[pace] / 60) - words


def estimate_speech(phrase, pace="normal", language="pt"):
    """Seconds of a short phrase, where counting words is less accurate."""
    pauses = len(re.findall(r"[,;:.!?…](?=\s)", phrase))
    seconds = check.syllables(phrase, language) / 5.2 + 0.15 * pauses
    return seconds * PACES["normal"] / PACES[pace]


def pluralize(count, name="word"):
    return f"{count} {name}" + ("" if count == 1 else "s")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="text file with the script (UTF-8)")
    parser.add_argument("--pace", choices=PACES, default="normal")
    parser.add_argument("--language", choices=check.NUMBERS, default="pt",
                        help="used in scripts with times")
    parser.add_argument("--target", type=int, help="desired duration in seconds")
    args = parser.parse_args()
    if args.target is not None and args.target <= 0:
        parser.error("--target must be greater than zero")

    text, times = script.read_with_times(args.file)
    if times:
        for number, (phrase, start, end) in enumerate(
                zip(text.splitlines(), times, times[1:] + [None]), 1):
            speech = estimate_speech(phrase, args.pace, args.language)
            room = ("until the end of the video" if end is None
                    else f"{end - start:.1f}s available")
            warning = "  TOO LONG" if end is not None and speech > end - start else ""
            print(f"{number}. speech takes about {speech:.1f}s, {room}" + warning)
        return
    words, seconds = estimate(text, args.pace)
    print(f"{pluralize(words)}, about {pluralize(seconds, 'second')} ({args.pace})")
    if args.target is not None:
        adjustment = adjustment_for_target(words, args.target, args.pace)
        if adjustment > 0:
            print(f"For {pluralize(args.target, 'second')}, add about {pluralize(adjustment)}.")
        elif adjustment < 0:
            print(f"For {pluralize(args.target, 'second')}, cut about {pluralize(-adjustment)}.")
        else:
            print(f"The script already meets the target of {pluralize(args.target, 'second')}.")


if __name__ == "__main__":
    main()
