"""Narrates several scripts in a row, with Libra or Voice Studio, one checked audio file for each."""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

import saved_phrases
import libra
import narrate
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


def in_minutes(seconds):
    return f"{max(1, round(seconds / 60))} min"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scripts", nargs="+", help=".txt files, or a folder with them")
    parser.add_argument("--folder", required=True, help="where to save the narrations")
    narrate.add_recording_options(parser)
    voicestudio.add_confirmation(parser)
    args = parser.parse_args()
    narrate.check_sample(parser, args)
    if not args.libra:
        voicestudio.require_confirmation(args.confirm)
    elif libra.missing_files():
        sys.exit(libra.NOT_DOWNLOADED)
    try:
        scripts = list_scripts(args.scripts)
    except ValueError as error:
        sys.exit(f"Cannot start: {error}.")
    # Reads them all first, so a file with a problem doesn't show up only at the end.
    sizes = {file: len(script.read(file)) for file in scripts}
    folder = Path(args.folder)
    folder.mkdir(parents=True, exist_ok=True)

    done, failures, spent, characters_done = [], [], 0, 0
    for position, file in enumerate(scripts, 1):
        output = folder / f"{file.stem}.mp3"
        print(f"\n[{position} of {len(scripts)}] {file.name}",
              flush=True)
        if output.exists():
            print("It was already done.", flush=True)
            done.append(f"{output.name}: was already done")
            continue
        if not args.libra and not voicestudio.is_open():
            sys.exit(f"{voicestudio.NO_RESPONSE}\nWhat is done has been saved: run the same "
                     "command to continue.")
        start = time.monotonic()
        partial = set_aside_partial(output)
        code = subprocess.run(build_command(file, output, args, partial)).returncode
        if not output.exists():
            failures.append(file.name)
            continue
        if partial:
            shutil.rmtree(partial)
        done.append(output.name + (": has phrases to CHECK" if code else ": ok"))
        spent += time.monotonic() - start
        characters_done += sizes[file]
        missing = sum(sizes[r] for r in scripts[position:] if not (folder / f"{r.stem}.mp3").exists())
        if missing:
            print(f"About {in_minutes(spent / characters_done * missing)} left.", flush=True)

    print("\nSummary")
    for line in done + [name + ": failed" for name in failures]:
        print(f"- {line}")
    if failures:
        sys.exit("Run the same command to retry only what is missing.")


if __name__ == "__main__":
    main()
