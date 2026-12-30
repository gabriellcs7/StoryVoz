"""Puts an existing narration on a finished video, each line at the time of its scene.

The script has the time at the start of each line, like: [0:03] Hello. The picture is
copied without quality loss, and the original sound gets lower while the voice speaks.
"""
import argparse
import array
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import saved_phrases
import generate_captions
import script
import sync
import volume
from narrate import level

REDUCTION = 12    # dB taken from the original sound during speech
RAMP = 0.25    # seconds to go down and to come back
FORMATS = (".mp4", ".mov", ".mkv")


def read_wav(file):
    with wave.open(str(file)) as audio:
        return array.array("h", audio.readframes(audio.getnframes())), audio.getframerate()


def wav_duration(file):
    with wave.open(str(file)) as audio:
        return audio.getnframes() / audio.getframerate()


def inspect_video(video):
    """Returns the duration, in seconds, and whether the video has sound."""
    output = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
         "-of", "default=nw=1", str(video)],
        capture_output=True, encoding="utf-8", errors="replace", check=True).stdout
    data = output.split()
    if "codec_type=video" not in data:
        raise ValueError("the file has no picture")
    duration = [d.partition("=")[2] for d in data if d.startswith("duration=")]
    return float(duration[0]), "codec_type=audio" in data


def find_overflows(times, durations, total):
    """Lines that don't fit: (number, seconds over, seconds of the scene)."""
    overflows = []
    for number, (start, end, speech) in enumerate(
            zip(times, times[1:] + [total], durations), 1):
        if speech > end - start:
            overflows.append((number, speech - (end - start), max(0.0, end - start)))
    return overflows


def build_track(files, times, total, destination):
    """An audio track as long as the video, with each line at its time."""
    track = rate = None
    for file, time in zip(files, times):
        speech, speech_rate = read_wav(file)
        if track is None:
            rate = speech_rate
            track = array.array("h", bytes(2 * round(total * rate)))
        if speech_rate != rate:
            raise ValueError("the clips have different sample rates")
        start = round(time * rate)
        speech = level(speech)[:len(track) - start]
        track[start:start + len(speech)] = speech
    with wave.open(str(destination), "wb") as audio:
        audio.setparams((1, 2, rate, 0, "NONE", ""))
        audio.writeframes(track.tobytes())


def original_sound_filter(intervals):
    """Lowers the original sound during the lines, with a ramp at each end."""
    speaking = "+".join(f"clip(min((t-{a:.2f})/{RAMP}+1,({b:.2f}-t)/{RAMP}+1),0,1)"
                        for a, b in intervals)
    return f"volume='pow(10,-{REDUCTION}/20*min(1,{speaking}))':eval=frame"


def mix_audio(video, voice, intervals, destination):
    common = "aresample=48000:async=1:first_pts=0,aformat=channel_layouts=stereo"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(voice), "-i", str(video), "-filter_complex",
         f"[0:a]{common}[v];[1:a:0]{common},{original_sound_filter(intervals)}[o];"
         "[v][o]amix=inputs=2:duration=first:normalize=0[m]",
         "-map", "[m]", "-c:a", "pcm_f32le", str(destination)], check=True)


def write_video(video, audio, destination):
    subprocess.run(
        ["ffmpeg", "-v", "error", "-n", "-i", str(video), "-i", str(audio), "-map", "0:v:0",
         "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", str(destination)], check=True)


def build_captions(phrases, files, times, max_words=6):
    blocks, intervals = [], []
    for phrase, file, time in zip(phrases, files, times):
        parts = generate_captions.split_blocks(phrase, max_words)
        for block, (a, b) in zip(parts, sync.times(parts, *sync.analyze(file))):
            blocks.append(block)
            intervals.append((time + a, time + b))
    return generate_captions.srt_from_times(blocks, intervals)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video")
    parser.add_argument("script", help="text with the time of each line: [0:03] Hello.")
    parser.add_argument("narration",
                        help="narration made from this script with narrate.py")
    parser.add_argument("--output", required=True, help="new video; the original is not changed")
    parser.add_argument("--mute-original", action="store_true", help="keeps only the voice")
    parser.add_argument("--captions", metavar="FILE", help="also saves .srt captions")
    args = parser.parse_args()
    if Path(args.output).suffix.lower() not in FORMATS:
        parser.error("--output must end in " + ", ".join(FORMATS))
    if not Path(args.video).is_file():
        sys.exit("Video not found.")
    for path in filter(None, (args.output, args.captions)):
        if Path(path).exists():
            sys.exit(f"{path} already exists. Choose another name.")

    text, times = script.read_with_times(args.script)
    if not times:
        sys.exit("Each line of the script needs its time at the start, like: [0:03] Hello.")
    phrases = text.splitlines()
    try:
        folder, data = saved_phrases.open_saved(args.narration)
    except (OSError, ValueError):
        sys.exit("The saved phrases for this narration were not found.")
    saved = [f for _, f in sorted(data["phrases"].items(), key=lambda pair: int(pair[0]))]
    if [f["phrase"] for f in saved] != phrases:
        sys.exit("The script text changed after the narration. Record again with narrate.py "
                 "--reuse. Changing only the times doesn't require this.")
    files = [folder / f["versions"][f["chosen"] - 1]["file"] for f in saved]

    try:
        total, has_sound = inspect_video(args.video)
        durations = [wav_duration(file) for file in files]
        overflows = find_overflows(times, durations, total)
        if overflows:
            print("The video was not created, because these lines don't fit their scenes:")
            for number, excess, scene in overflows:
                print(f"{number}. {excess:.1f}s too long: {phrases[number - 1]}")
                fitting = [f"{number}:{v}" for v, version in enumerate(saved[number - 1]["versions"], 1)
                           if wav_duration(folder / version["file"]) <= scene]
                if fitting:
                    print(f"   fits with --choose {fitting[0]} in narrate.py")
            sys.exit("Shorten these lines, change the times or record with --pace fast.")
        intervals = [(t, t + d) for t, d in zip(times, durations)]
        with tempfile.TemporaryDirectory() as temporary:
            raw_track, voice, mix, final = (Path(temporary, f"{name}.wav")
                                            for name in ("raw", "voice", "mix", "final"))
            build_track(files, times, total, raw_track)
            volume.adjust(raw_track, voice)
            if has_sound and not args.mute_original:
                mix_audio(args.video, voice, intervals, mix)
                volume.adjust(mix, final)
            else:
                final = voice
            write_video(args.video, final, args.output)
        if args.captions:
            Path(args.captions).write_text(build_captions(phrases, files, times), encoding="utf-8")
            print(f"Captions saved to {args.captions}")
    except FileNotFoundError:
        sys.exit("ffmpeg not found.")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Could not build the video: {error}")
    print(f"Narrated video saved to {args.output}")


if __name__ == "__main__":
    main()
