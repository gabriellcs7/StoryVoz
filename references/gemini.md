# Google Gemini

Google voices, over the internet, with limited free use. In December 2026, Gemini models held the top three places in the [Brazilian Portuguese listener ranking](https://voicearena.com/tts-leaderboard/brazilian-portuguese).

## Before using it

Tell the person, in plain language:

- They need a Google account, to be 18 or older, and to create a key.
- In the free tier, Google [uses the texts and audio](https://ai.google.dev/gemini-api/terms) to improve its products. Don't send anything confidential.
- The daily limit is small and varies by account. They can see theirs on the [limits page](https://aistudio.google.com/rate-limit).
- **Commercial use:** Google doesn't claim to own the audio, and the terms mention professional use, but not monetized videos. The person should read the terms and decide.

## Key

The person creates the key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey) and stores it in the `GEMINI_API_KEY` environment variable. **Never ask them to paste the key into the chat.**

- **Windows:** in the Start menu, search for "Edit environment variables for your account", click New and fill in the name `GEMINI_API_KEY` and the key.
- **Mac and Linux:** add `export GEMINI_API_KEY="..."` to the `~/.zshrc` or `~/.bashrc` file.

Then the AI program in use must be closed and opened again. Check with `python scripts/verificar.py --para gemini`. If billing is on for the account, use may cost money: say so.

## Voices

| Male | Female |
|---|---|
| `Puck`: upbeat | `Sulafat`: warm |
| `Charon`: informative | `Kore`: firm |
| `Achird`: friendly | `Leda`: young |
| `Iapetus`: clear | `Laomedeia`: upbeat |

They all speak several languages, and Gemini recognizes the language of the text. There are others in the [full list](https://ai.google.dev/gemini-api/docs/speech-generation#voices).

## Narrate

    python scripts/gerar_audio.py roteiro.txt --ferramenta gemini --voz Puck --saida narracao.mp3

Without `--confirmar`, the script only shows the warning. Add it after the person agrees.

- **Tone and pace:** `--estilo "warm and cheerful, slightly fast"`, in English. It is not read aloud.
- The whole script is recorded **at once**, to use only one of the day's recordings. That is why there aren't several versions of each phrase.
- If the limit runs out, `--modelo-gemini lite` uses another model, with its own limit.

Measure the result, without spending anything else:

    python scripts/narrar_conferido.py roteiro.txt --idioma en --so-conferir narracao.mp3

If something comes out wrong, adjust the text or the [pronunciation](pronunciation.md) and ask before using another recording.
