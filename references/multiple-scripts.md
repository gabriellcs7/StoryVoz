# Several scripts at once

For when the person wants to narrate a series of videos with the same voice.

## Before starting

1. Adapt **all** the scripts and ask for approval of all of them together.
2. Save each one in a `.txt` file, with different names, in a folder of their own. The file name becomes the audio name.
3. If you are going to use Voice Studio, ask its question **once** for the whole queue.
4. If it is a new voice, narrate the shortest script first and wait for the person's approval. That way they don't find out at the end that they didn't like the voice.
5. Say that it will take a while and that the computer has to stay on. If it is Voice Studio, it has to stay open.

## Narrate

    python scripts/narrar_varios.py scripts-folder --pasta narracoes --confirmar --padrao feminina-jovem --idioma en

With Libra, replace `--confirmar --padrao feminina-jovem` with `--libra omar`. Gemini can't be used in the queue, because of the daily limit.

It accepts the same voice options as `narrar_conferido.py`: `--libra`, `--padrao`, `--voz`, `--idioma`, `--ritmo`, `--amostra` with `--texto-amostra`, `--tentativas` and `--rapido`. Run it in the background, if you can.

- After each narration, the script works out how much is left.
- If one script fails, the others continue.
- **If something stops halfway, run the same command.** It skips what is done and continues from the last recorded phrase.
- If a script changes after being narrated, use `--aproveitar`, as in [checked-narration.md](checked-narration.md). The queue doesn't record existing audio again.

## Deliver

Show the list in the summary and point out the narrations with phrases to **CHECK**. Each one has its own page to choose versions, in the `name-frases` folder.
