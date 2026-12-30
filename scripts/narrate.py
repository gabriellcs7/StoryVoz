"""Narrates phrase by phrase, with Libra or Voice Studio, and reports what did not pass the check.

Each phrase is recorded several times, transcribed and measured (pronunciation,
stutters, long pauses and rushing). The best version of each one is kept.
"""
import argparse
import array
import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
import wave
from pathlib import Path

import check
import estimate_duration
import saved_phrases
import generate_audio
import hard_words
import libra
import versions_page
import pronunciation
import script
import transcriber
import voicestudio
import volume
import bundled_voices


# The voices of the skill speak Portuguese. In other languages, a sample recorded on the
# spot, with this text, fixes the timbre and avoids the accent.
SAMPLE_TEXT = {
    "en": "To prepare your script, find the best voice and record the result. "
          "Then listen to a few options and choose your favorite. Ready to compare?",
    "es": "Para preparar el guion, busca la mejor voz y graba el resultado. "
          "Después, escucha algunas opciones y elige tu favorita. ¿Quieres comparar?",
    "fr": "Pour préparer le texte, cherchez la meilleure voix et enregistrez le résultat. "
          "Ensuite, écoutez quelques options et choisissez. Vous voulez comparer ?",
    "it": "Per preparare il testo, cerca la voce migliore e registra il risultato. "
          "Poi ascolta alcune opzioni e scegli la tua preferita. Vuoi confrontare?",
}


def split_phrases(text):
    """One phrase per item; a question goes with its answer, so it isn't rushed."""
    phrases = []
    for line in text.splitlines():
        # Only splits before a capital letter, to keep acronyms like "I.A. eu" together.
        phrases += [f for f in re.split(r'(?<=[.!?…])\s+(?=[A-ZÀ-Ý"“¿¡])', line.strip()) if f]
    joined = []
    for phrase in phrases:
        if joined and joined[-1].endswith("?") and joined[-1].count("?") == 1:
            joined[-1] += " " + phrase
        else:
            joined.append(phrase)
    return joined


def trim(samples, rate, limit=500, padding=0.08):
    """Removes the silence at the start and at the end (16-bit samples, one channel)."""
    loud = [i for i, value in enumerate(samples) if abs(value) > limit]
    if not loud:
        return samples
    margin = int(rate * padding)
    return samples[max(0, loud[0] - margin):loud[-1] + margin]


def level(samples, target=3000, limit=500):
    """Evens out the volume of the phrases, which varies between recordings."""
    loud = [value for value in samples if abs(value) > limit]
    if not loud:
        return samples
    average = (sum(value * value for value in loud) / len(loud)) ** 0.5
    peak = max(abs(value) for value in samples)
    gain = min(target / average, 32000 / peak)
    return array.array("h", (int(value * gain) for value in samples))


def join_clips(files, destination, pause=0.25):
    """Joins the WAVs, trimmed and at the same volume, with the same pause between phrases."""
    output, rate = array.array("h"), None
    for file in files:
        with wave.open(str(file)) as audio:
            if audio.getnchannels() != 1 or audio.getsampwidth() != 2:
                raise ValueError("expected mono 16-bit audio")
            if rate not in (None, audio.getframerate()):
                raise ValueError("the clips have different sample rates")
            rate = audio.getframerate()
            clip = array.array("h", audio.readframes(audio.getnframes()))
        if output:
            output.extend([0] * int(rate * pause))
        output.extend(level(trim(clip, rate)))
    with wave.open(str(destination), "wb") as audio:
        audio.setparams((1, 2, rate, 0, "NONE", ""))
        audio.writeframes(output.tobytes())


def wav_request(text, voice, args, seed, speed=1.0):
    request = generate_audio.build_request(text, voice, tool="voicestudio",
                                       language=args.language, seed=seed, gender=args.gender)
    body = json.loads(request.data)
    body.update(response_format="wav", speed=speed)
    request.data = json.dumps(body).encode()
    return request


def request_with_sample(text, sample, sample_text, language, seed, speed=1.0):
    """Requests speech that imitates the sample, without creating a profile in the program."""
    body, headers = voicestudio.build_form(
        {"text": text, "ref_text": sample_text, "language": language, "num_step": 32,
         "seed": seed, "speed": speed, "effect_preset": "raw"}, sample)
    return urllib.request.Request(f"{voicestudio.BASE}/generate", body, headers,
                                  method="POST")


def compute_speed(text, pace):
    speed = estimate_duration.PACES[pace] / estimate_duration.PACES["normal"]
    if "?" in text:    # questions tend to come out rushed
        speed *= 0.92
    return round(speed, 2)


def record(destination, text, args, voice, sample, seed):
    speed = compute_speed(text, args.pace)
    if sample:
        request = request_with_sample(text, *sample, args.language, seed, speed)
    else:
        request = wav_request(text, voice, args, seed, speed)
    destination.write_bytes(generate_audio.download(request))


def narrate_phrases(phrases, record_version, evaluate_version, minimum, maximum, on_finish,
                    recorders=1):
    """Records some versions, up to `recorders` at a time, while checking the previous ones.

    Each phrase has at least `minimum` versions; if none passes, up to `maximum`.
    `on_finish(phrase, versions, chosen)` is called in phrase order. Each version
    has (passed, score, file, problems); `chosen` counts from 1.
    """
    slots = threading.Semaphore(recorders)

    def record_and_check(phrase, attempt):
        with slots:
            file = record_version(phrase, attempt)
        return file, checker.submit(evaluate_version, phrase, file)

    def finish(phrase, versions):
        evaluated = []

        def add(file, check_result):
            score, problems = check_result.result()
            evaluated.append((not problems, score, file, problems))

        for version in versions:
            add(*version.result())
        while not any(a[0] for a in evaluated) and len(evaluated) < maximum:
            add(*record_and_check(phrase, len(evaluated) + 1))
        best = max(evaluated, key=lambda a: a[:2])
        on_finish(phrase, evaluated, evaluated.index(best) + 1)

    recorder = concurrent.futures.ThreadPoolExecutor(max_workers=recorders)
    # A single checker: the transcription already uses several processor cores.
    checker = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    try:
        queue = [(phrase, [recorder.submit(record_and_check, phrase, attempt)
                           for attempt in range(1, minimum + 1)]) for phrase in phrases]
        for phrase, versions in queue:
            finish(phrase, versions)
    finally:
        recorder.shutdown(cancel_futures=True)
        checker.shutdown(cancel_futures=True)


def add_recording_options(parser):
    parser.add_argument("--voice", default="default", help="Voice Studio profile")
    parser.add_argument("--preset", choices=bundled_voices.load(),
                        help=(f"voice that comes with the skill ({bundled_voices.FIRST} by "
                              "default)"))
    parser.add_argument("--libra", choices=libra.load_voices(), metavar="VOICE",
                        help="Libra voice, without Voice Studio: " + ", ".join(libra.load_voices()))
    parser.add_argument("--sample", metavar="AUDIO",
                        help="up to 20 seconds of audio with the voice to use")
    parser.add_argument("--sample-text", metavar="FILE",
                        help="text spoken in --sample")
    parser.add_argument("--language", choices=["pt", "en", "es", "fr", "it"],
                        help="pt by default")
    parser.add_argument("--pace", choices=estimate_duration.PACES,
                        help="normal by default")
    parser.add_argument("--takes", type=int, choices=range(1, 7), default=3)
    parser.add_argument("--quick", action="store_true",
                        help="keeps the first approved version of each phrase (for drafts)")


def check_sample(parser, args):
    if bool(args.sample) != bool(args.sample_text):
        parser.error("use --sample and --sample-text together")
    if (args.voice != "default") + bool(args.sample) + bool(args.preset) + bool(args.libra) > 1:
        parser.error("choose only one voice: --libra, --preset, --voice or --sample")
    if args.sample and not Path(args.sample).is_file():
        parser.error("the --sample audio was not found")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", help="script as text (UTF-8)")
    parser.add_argument("--output", default="narration.mp3")
    add_recording_options(parser)
    parser.add_argument("--reuse", metavar="NARRATION",
                        help=("previous narration: keeps the voice and the phrases that didn't "
                              "change"))
    parser.add_argument("--redo", type=int, nargs="+", default=[], metavar="N",
                        help="numbers of the phrases to record again, with --reuse")
    parser.add_argument("--choose", nargs="+", default=[], metavar="N:V",
                        help="uses another recorded version: 2:3 is phrase 2, version 3")
    parser.add_argument("--model", default=transcriber.MODEL, help="faster-whisper model")
    parser.add_argument("--download-model", action="store_true")
    parser.add_argument("--check-only", metavar="AUDIO",
                        help="only measures existing audio, without recording anything")
    voicestudio.add_confirmation(parser)
    args = parser.parse_args()
    check_sample(parser, args)
    if (args.redo or args.choose) and not args.reuse:
        parser.error("give the previous narration in --reuse")
    if args.reuse and (args.voice != "default" or args.preset or args.libra or args.language
                            or args.sample or args.pace):
        parser.error("--reuse already keeps the voice, language and pace of the previous narration")
    if not (args.check_only or args.reuse or args.libra):
        voicestudio.require_confirmation(args.confirm)

    text, times = script.read_with_times(args.file)
    try:
        dictionary = pronunciation.load()
    except (OSError, ValueError) as error:
        sys.exit(f"Could not read {pronunciation.PATH}: {error}")

    if args.check_only or not args.reuse:
        args.language, args.pace = args.language or "pt", args.pace or "normal"
        default_voice = args.preset or bundled_voices.FIRST
        voices = libra.load_voices() if args.libra else bundled_voices.load()
        args.gender = voices[args.libra or default_voice]["gender"]
    if args.check_only:
        dictionary = pronunciation.for_language(dictionary, args.language)
        listen = transcriber.load_listener(args.model, args.download_model)
        hard = [word for word, _ in hard_words.find(text, args.language, dictionary)]
        _, problems = check.evaluate(text, listen(args.check_only, args.language),
                                     pronunciation.apply(text, dictionary), args.language, hard)
        print("\n".join(problems) or "No defects found.")
        sys.exit(2 if problems else 0)

    output = Path(args.output)
    phrases_folder = saved_phrases.folder_for(output)
    for path in (output, phrases_folder):
        if path.exists():
            sys.exit(f"{path} already exists. Choose another name in --output.")
    engine = "libra" if args.libra else "voicestudio"
    if args.reuse:
        try:
            previous_folder, previous = saved_phrases.open_saved(args.reuse)
        except (OSError, ValueError):
            sys.exit("The saved phrases for this narration were not found.")
        args.voice, args.gender = previous["voice"], previous["gender"]
        args.language = previous["language"]
        args.pace, engine = previous.get("pace", "normal"), previous.get("engine", "voicestudio")
    dictionary = pronunciation.for_language(dictionary, args.language)
    if engine == "libra":
        dictionary = pronunciation.for_libra(dictionary, args.language)
    items = [(number, phrase, pronunciation.apply(phrase, dictionary))
             for number, phrase in enumerate(
                 text.splitlines() if times else split_phrases(text), 1)]
    if any(not 1 <= number <= len(items) for number in args.redo):
        sys.exit(f"The script has {len(items)} phrases. Check the numbers in --redo.")

    sample, reused, pending = None, [], [(item, 0) for item in items]
    if args.reuse:
        try:
            saved_phrases.choose(previous["phrases"], args.choose)
        except ValueError as error:
            sys.exit(f"Invalid choice: {error}.")
        reused, pending = saved_phrases.split_reused(items, previous["phrases"], args.redo)
        if previous["sample"]:
            sample = (previous_folder / previous["sample"], previous["sample_text"])
        nothing_new = not (pending or args.choose) and len(reused) == len(previous["phrases"])
        if nothing_new and previous.get("complete", True):
            sys.exit("Nothing changed in the script. Use --redo to record a phrase again.")
    listen = None
    if pending:    # changing versions records nothing, so no voice program is needed
        if engine == "voicestudio":
            voicestudio.require_confirmation(args.confirm)
        elif libra.missing_files():
            sys.exit(libra.NOT_DOWNLOADED)
        listen = transcriber.load_listener(args.model, args.download_model)
        if engine == "libra":
            record_libra = libra.load_narrator()
        hard = {item[0]: [word for word, _ in hard_words.find(item[1], args.language, dictionary)]
                for item, _ in pending}
        if any(hard.values()):
            print("Words the voice may get wrong: " + "; ".join(
                f"{', '.join(words)} (phrase {number})" for number, words in hard.items() if words)
                + ". To teach them, use pronunciation.py.", flush=True)
    elif not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found.")
    if args.sample:
        sample_text = script.read(args.sample_text)
        sample = (Path(args.sample), pronunciation.apply(sample_text, dictionary))
    voice = args.libra or args.voice
    if voice == "default" and not sample and args.language == "pt":
        sample = bundled_voices.sample(default_voice)

    failed, new_phrases = [], None
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary)
        try:
            if voice == "default" and not sample:
                # Without a sample, the voice would change its timbre in each phrase.
                sample = (folder / "sample.wav", SAMPLE_TEXT[args.language])
                sample[0].write_bytes(generate_audio.download(
                    wav_request(sample[1], voice, args, generate_audio.DEFAULT_SEED)))
            new_phrases = saved_phrases.SavedPhrases(
                phrases_folder, voice, args.gender, args.language, sample, args.pace, engine)
            for (number, phrase, spoken), data in reused:
                versions = [(previous_folder / v["file"], v["problems"]) for v in data["versions"]]
                new_phrases.add_phrase(number, phrase, spoken, versions, data["chosen"],
                                       data["seed"])
                print(f"kept     {number}. {phrase}", flush=True)

            def record_version(pending_item, attempt):
                (number, _, spoken), last_seed = pending_item
                file = folder / f"{number}-{last_seed + attempt}.wav"
                if engine == "libra":
                    record_libra(file, spoken, voice, args.language, last_seed + attempt, args.pace)
                else:
                    record(file, spoken, args, voice, sample, last_seed + attempt)
                return file

            def evaluate_version(pending_item, file):
                number, phrase, spoken = pending_item[0]
                return check.evaluate(phrase, listen(file, args.language), spoken, args.language,
                                      hard[number])

            def on_finish(pending_item, versions, chosen):
                number, phrase, spoken = pending_item[0]
                passed, _, _, problems = versions[chosen - 1]
                # Saves the highest possible seed, so that redoing always brings something new.
                new_phrases.add_phrase(
                    number, phrase, spoken, [version[2:] for version in versions], chosen,
                    pending_item[1] + 2 * args.takes,
                    copy=lambda source, destination: join_clips([source], destination))
                if not passed:
                    failed.append(number)
                print(f"{'ok      ' if passed else 'CHECK   '} {number}. {phrase}", flush=True)
                for problem in problems:
                    print(f"            {problem}", flush=True)

            narrate_phrases(pending, record_version, evaluate_version,
                            1 if args.quick else args.takes, 2 * args.takes, on_finish,
                            libra.simultaneous() if engine == "libra" else 1)
        except OSError as error:
            if isinstance(error, urllib.error.HTTPError):
                warning = (f"Voice Studio refused the request (HTTP {error.code}). Check the chosen "
                           "voice.")
            elif engine == "libra":
                warning = f"The recording stopped: {error}"
            else:
                warning = voicestudio.NO_RESPONSE
            if new_phrases and new_phrases.data["phrases"]:
                warning += (f"\nThe finished phrases are in {phrases_folder}. Continue where it "
                            "stopped with --reuse and that folder, and another name in --output.")
            sys.exit(warning)

        joined_path = folder / "joined.wav"
        join_clips(new_phrases.files(), joined_path)
        volume.adjust(joined_path, output)
        new_phrases.finish()
    page = versions_page.save(phrases_folder, new_phrases.data, output.name)
    print(f"To listen and choose the versions, open {page}")
    if times:
        print("To put each line on its scene, use place_on_video.py.")
    print(f"Narration saved to {output}. Phrases to check by ear: {len(failed)}.")
    sys.exit(2 if failed else 0)


if __name__ == "__main__":
    main()
