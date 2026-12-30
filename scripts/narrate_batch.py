"""Narrates several scripts in a row, with Libra or Voice Studio, one checked audio file for each.

With --each-language, the scripts are versions of the same one (en.txt, pt.txt...). With --video,
each narration also goes on a copy of the video, with captions.
"""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

import check
import estimate_duration
import libra
import narrate
import place_on_video
import saved_phrases
import script
import voicestudio


def list_scripts(paths):
    """Accepts files and folders; from a folder, it uses the .txt files in name order."""
    scripts = []
    for path in map(Path, paths):
        scripts += sorted(path.glob("*.txt")) if path.is_dir() else [path]
    names = [r.stem.lower() for r in scripts]
    repeated = {name for name in names if names.count(name) > 1}
    if repeated:
        raise ValueError(f"there are scripts with the same name: {', '.join(sorted(repeated))}")
    if not scripts:
        raise ValueError("no .txt scripts were found")
    return scripts


def set_aside_partial(output):
    """If the narration stopped halfway, returns the folder with the finished phrases."""
    phrases = saved_phrases.folder_for(output)
    partial = output.with_name(f"{output.stem}-partial")
    if (phrases / saved_phrases.INDEX).is_file():
        # The new folder already has everything from the previous partial one.
        if (partial / saved_phrases.INDEX).is_file():
            shutil.rmtree(partial)
        phrases.rename(partial)
    return partial if (partial / saved_phrases.INDEX).is_file() else None


def voice_options(args):
    options = ["--voice", args.voice, "--takes", str(args.takes)]
    for name in ("preset", "libra", "language", "pace", "sample", "sample_text"):
        if getattr(args, name):
            options += ["--" + name.replace("_", "-"), getattr(args, name)]
    return options


def build_command(file, output, args, partial):
    command = [sys.executable, narrate.__file__, str(file), "--output", str(output)]
    if args.confirm:
        command.append("--confirm")
    if args.quick:
        command.append("--quick")
    # When continuing, the voice comes from the phrases that were ready.
    return command + (["--reuse", str(partial)] if partial else voice_options(args))


def check_languages(scripts):
    for file in scripts:
        if file.stem not in check.NUMBERS:
            raise ValueError(f"{file.name} must have the name of a language: "
                             + ", ".join(f"{language}.txt" for language in check.NUMBERS))


def check_times(scripts, texts, duration, args):
    """Stops before recording if a script has no times or has lines that clearly don't fit."""
    problems = []
    first = len(texts[scripts[0]][0].splitlines())
    for file in scripts:
        text, times = texts[file]
        lines = text.splitlines()
        if not times:
            problems.append(f"{file.name}: each line needs its time, like [0:03] Hello.")
            continue
        if args.each_language and len(lines) != first:
            problems.append(f"{file.name}: has {len(lines)} lines, and {scripts[0].name} has {first}")
        language = file.stem if args.each_language else args.language or "pt"
        for number, (line, start, end) in enumerate(zip(lines, times, times[1:] + [duration]), 1):
            speech = estimate_duration.estimate_speech(line, args.pace or "normal", language)
            # The estimate is approximate: here it only refuses what is well over.
            if speech > 1.15 * (end - start):
                problems.append(f"{file.name}, line {number}: takes about {speech:.1f}s, but the "
                                f"scene has {max(0, end - start):.1f}s")
    if problems:
        raise ValueError("\n- ".join(["fix the scripts first", *problems]))


def text_changed(file, output):
    """Whether the script is different from the one in the finished narration."""
    try:
        phrases = saved_phrases.open_saved(output)[1]["phrases"]
    except (OSError, ValueError):
        return False
    saved = [data.get("phrase") for _, data in sorted(phrases.items(), key=lambda p: int(p[0]))]
    return saved != script.read(file).splitlines()


def place(file, output, args):
    """Puts the narration on a copy of the video. Returns whether it worked."""
    video, captions = output.with_suffix(Path(args.video).suffix.lower()), output.with_suffix(".srt")
    command = [sys.executable, place_on_video.__file__, args.video, str(file), str(output),
               "--output", str(video)]
    if not captions.exists():
        command += ["--captions", str(captions)]
    if args.mute_original:
        command.append("--mute-original")
    return subprocess.run(command).returncode == 0


def in_minutes(seconds):
    return f"{max(1, round(seconds / 60))} min"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scripts", nargs="+", help=".txt files, or a folder with them")
    parser.add_argument("--folder", required=True, help="where to save the narrations")
    parser.add_argument("--each-language", action="store_true",
                        help="the file name is the language of the script: en.txt, pt.txt...")
    parser.add_argument("--video", help="also puts each narration on a copy of this video")
    parser.add_argument("--mute-original", action="store_true",
                        help="with --video, keeps only the voice")
    narrate.add_recording_options(parser)
    voicestudio.add_confirmation(parser)
    args = parser.parse_args()
    narrate.check_sample(parser, args)
    if args.each_language and args.language:
        parser.error("with --each-language, the language comes from the file names")
    if args.mute_original and not args.video:
        parser.error("--mute-original needs --video")
    if args.video and Path(args.video).suffix.lower() not in place_on_video.FORMATS:
        parser.error("the video must be " + ", ".join(place_on_video.FORMATS))
    if not args.libra:
        voicestudio.require_confirmation(args.confirm)
    elif libra.missing_files():
        sys.exit(libra.NOT_DOWNLOADED)
    try:
        scripts = list_scripts(args.scripts)
        if args.each_language:
            check_languages(scripts)
        # Reads them all first, so a file with a problem doesn't show up only at the end.
        texts = {file: script.read_with_times(file) for file in scripts}
        if args.video:
            check_times(scripts, texts, place_on_video.inspect_video(args.video)[0], args)
    except ValueError as error:
        sys.exit(f"Cannot start: {error}.")
    except (OSError, subprocess.CalledProcessError):
        sys.exit("Cannot start: the video could not be read. Check the file and that ffmpeg is "
                 "installed.")
    sizes = {file: len(texts[file][0]) for file in scripts}
    folder = Path(args.folder)
    folder.mkdir(parents=True, exist_ok=True)

    done, failures, spent, characters_done = [], [], 0, 0
    for position, file in enumerate(scripts, 1):
        output = folder / f"{file.stem}.mp3"
        print(f"\n[{position} of {len(scripts)}] {file.name}",
              flush=True)
        final = output.with_suffix(Path(args.video).suffix.lower()) if args.video else output
        if final.exists():
            print("It was already done.", flush=True)
            done.append(f"{final.name}: was already done")
            continue
        if args.video and output.exists():
            if text_changed(file, output):    # a line was shortened to fit: records only that one
                output.replace(output.with_name(f"{output.stem}-previous.mp3"))
            elif place(file, output, args):
                done.append(f"{final.name}: ok")
                continue
            else:
                failures.append(f"{file.name}: the voice is ready, but not on the video")
                continue
        if not args.libra and not voicestudio.is_open():
            sys.exit(f"{voicestudio.NO_RESPONSE}\nWhat is done has been saved: run the same "
                     "command to continue.")
        start = time.monotonic()
        partial = set_aside_partial(output)
        options = argparse.Namespace(**vars(args))
        if args.each_language:
            options.language = file.stem
        code = subprocess.run(build_command(file, output, options, partial)).returncode
        if not output.exists():
            failures.append(f"{file.name}: failed")
            continue
        if partial:
            shutil.rmtree(partial)
        if args.video and not place(file, output, args):
            failures.append(f"{file.name}: the voice is ready, but not on the video")
        else:
            done.append(final.name + (": has phrases to CHECK" if code else ": ok"))
        spent += time.monotonic() - start
        characters_done += sizes[file]
        missing = sum(sizes[r] for r in scripts[position:]
                      if not (folder / f"{r.stem}.mp3").exists())
        if missing:
            print(f"About {in_minutes(spent / characters_done * missing)} left.", flush=True)

    print("\nSummary")
    for line in done + failures:
        print(f"- {line}")
    if failures:
        sys.exit("Run the same command to retry only what is missing.")


if __name__ == "__main__":
    main()
