# Checked narration (Libra and Voice Studio)

Use it whenever you deliver a narration made with Libra or Voice Studio. With Voice Studio open:

    python scripts/narrate.py script.txt --confirm --preset young-female --language en --output narration.mp3

With Libra, replace `--confirm --preset young-female` with `--libra omar`. It doesn't need the `--confirm` in the examples below.

Replace `--preset` with `--voice "My Voice"` for a profile, or with `--sample` and `--sample-text` for a voice chosen in [other-voices.md](other-voices.md).

## What it does

1. Splits the script into phrases; a question goes together with its answer.
2. Records each phrase 3 times (`--takes`), or up to twice that if none passes. While it records one, it already checks the previous one.
3. Transcribes each recording and looks for different pronunciation, stutters, long pauses, dragging or rushed speech, unclear words, questions that sound like statements and [hard words](pronunciation.md) that weren't recognized.
4. Joins the best ones with the same pause and the same volume, close to -14 LUFS, the reference used on social media.

Libra records up to three versions at the same time, depending on the processor. In Voice Studio, expect about half a minute per phrase with a graphics card, and much longer without one. Tell the person before starting.

**For drafts**, add `--quick`: it keeps the first approved version of each phrase and takes about half the time. Use it to test hooks and pace. For the final version, record without it, to choose from three.

## Choosing by ear

The script's score measures defects, but only the person knows which version sounds best. Next to `narration.mp3` there is a `narration-phrases` folder, with all the recorded versions and the `choose.html` page. Open it or show it to the person. There they can listen to the versions of each phrase, select their favorites and copy a request such as "use version 3 for phrase 2".

With the choice:

    python scripts/narrate.py script.txt --reuse narration.mp3 --choose 2:3 5:1 --output narration-2.mp3

Swapping versions takes seconds: it records nothing and doesn't use Voice Studio. If the person also asks to redo a phrase, add `--redo` and `--confirm` to the same command.

Don't delete the folder: it is what makes it possible to change one part without recording everything.

## Redoing a single phrase

If the person doesn't like phrase 3:

    python scripts/narrate.py script.txt --confirm --reuse narration.mp3 --redo 3 --output narration-2.mp3

- The numbers are the ones the script shows while recording. You can give several: `--redo 3 5`.
- If the text or pronunciation of a phrase changed, `--redo` isn't needed: the script records only what is different.
- The voice, language and pace stay the same, so don't use `--language` here.
- If Voice Studio stops halfway, the finished phrases are kept: use the folder in `--reuse` to continue.

Make the captions again afterwards, because the times change.

## Afterwards

- Lines marked **CHECK** still have a measured defect. Show them to the person. For pronunciation, use the dictionary ([pronunciation.md](pronunciation.md)) or rewrite the phrase, and redo only that phrase.
- **The check doesn't guarantee a perfect narration.** The transcription also makes mistakes and doesn't judge whether the voice sounds natural. Always ask the person to listen.
- **"Question: it may sound like a statement"** is a hint, taken from the punctuation the transcription heard. If the versions stay like that, reword the phrase so the words make the question clear, such as "Do you want more?" instead of "Want more?".
- The pace limits were tuned for Portuguese. In other languages, treat the warnings about dragging or rushed speech as a hint.

## Requirements

`python scripts/check_setup.py --for voicestudio` (or `--for libra`) shows what is missing and how to install it.

`ffmpeg` and `faster-whisper` (`pip install faster-whisper`). The first time, it downloads a model of about 500 MB: ask for the person's approval before using `--download-model`.

To measure finished audio, including from ElevenLabs or Gemini, without recording anything:

    python scripts/narrate.py script.txt --language en --check-only narration.mp3
