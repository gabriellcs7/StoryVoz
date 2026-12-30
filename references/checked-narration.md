# Checked narration (Libra and Voice Studio)

Use it whenever you deliver a narration made with Libra or Voice Studio. With Voice Studio open:

    python scripts/narrar_conferido.py roteiro.txt --confirmar --padrao feminina-jovem --idioma en --saida narracao.mp3

With Libra, replace `--confirmar --padrao feminina-jovem` with `--libra omar`. It doesn't need the `--confirmar` in the examples below.

Replace `--padrao` with `--voz "My Voice"` for a profile, or with `--amostra` and `--texto-amostra` for a voice chosen in [other-voices.md](other-voices.md).

## What it does

1. Splits the script into phrases; a question goes together with its answer.
2. Records each phrase 3 times (`--tentativas`), or up to twice that if none passes. While it records one, it already checks the previous one.
3. Transcribes each recording and looks for different pronunciation, stutters, long pauses, dragging or rushed speech, unclear words and questions that sound like statements.
4. Joins the best ones with the same pause and the same volume, close to -14 LUFS, the reference used on social media.

In Voice Studio, expect about half a minute per phrase with a graphics card, and much longer without one. Tell the person before starting.

**For drafts**, add `--rapido`: it keeps the first approved version of each phrase and takes about half the time. Use it to test hooks and pace. For the final version, record without it, to choose from three.

## Choosing by ear

The script's score measures defects, but only the person knows which version sounds best. Next to `narracao.mp3` there is a `narracao-frases` folder, with all the recorded versions and the `escolher.html` page. Open it or show it to the person. There they can listen to the versions of each phrase, select their favorites and copy a request such as "use version 3 for phrase 2".

With the choice:

    python scripts/narrar_conferido.py roteiro.txt --aproveitar narracao.mp3 --escolher 2:3 5:1 --saida narracao-2.mp3

Swapping versions takes seconds: it records nothing and doesn't use Voice Studio. If the person also asks to redo a phrase, add `--refazer` and `--confirmar` to the same command.

Don't delete the folder: it is what makes it possible to change one part without recording everything.

## Redoing a single phrase

If the person doesn't like phrase 3:

    python scripts/narrar_conferido.py roteiro.txt --confirmar --aproveitar narracao.mp3 --refazer 3 --saida narracao-2.mp3

- The numbers are the ones the script shows while recording. You can give several: `--refazer 3 5`.
- If the text or pronunciation of a phrase changed, `--refazer` isn't needed: the script records only what is different.
- The voice, language and pace stay the same, so don't use `--idioma` here.
- If Voice Studio stops halfway, the finished phrases are kept: use the folder in `--aproveitar` to continue.

Make the captions again afterwards, because the times change.

## Afterwards

- Lines marked **CHECK** still have a measured defect. Show them to the person. For pronunciation, use the dictionary ([pronunciation.md](pronunciation.md)) or rewrite the phrase, and redo only that phrase.
- **The check doesn't guarantee a perfect narration.** The transcription also makes mistakes and doesn't judge whether the voice sounds natural. Always ask the person to listen.
- **"Question: it may sound like a statement"** is a hint, taken from the punctuation the transcription heard. If the versions stay like that, reword the phrase so the words make the question clear, such as "Do you want more?" instead of "Want more?".
- The pace limits were tuned for Portuguese. In other languages, treat the warnings about dragging or rushed speech as a hint.

## Requirements

`python scripts/verificar.py --para voicestudio` (or `--para libra`) shows what is missing and how to install it.

`ffmpeg` and `faster-whisper` (`pip install faster-whisper`). The first time, it downloads a model of about 500 MB: ask for the person's approval before using `--baixar-modelo`.

To measure finished audio, including from ElevenLabs or Gemini, without recording anything:

    python scripts/narrar_conferido.py roteiro.txt --idioma en --so-conferir narracao.mp3
