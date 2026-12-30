# ElevenLabs

The scripts run from the skill folder. The key comes from the `ELEVENLABS_API_KEY` environment variable: never ask the person to paste it into the chat. To find out whether it is already set, run `python scripts/check_setup.py --for elevenlabs`.

## Search for voices

    python scripts/search_voices.py --language en --gender female --output vozes.json

- `--language`: `pt`, `en`, `es`, `fr` or `it`. For an accent, add `--locale`, such as `en-US` or `es-MX`.
- If nothing comes back, repeat with `--locale ""`.
- If there is no key or the search fails, point to the [voice library](https://elevenlabs.io/app/voice-library) with the filters to use. Don't make up voices.

Present the result as in [recommending-voices.md](recommending-voices.md).

## Listen side by side

Keep in `vozes.json` only the voices you are going to recommend and run:

    python scripts/comparison_page.py vozes.json --output vozes.html

## Generate the audio (only if the person asks)

    python scripts/generate_audio.py roteiro.txt --voice VOICE_ID --output narracao.mp3

This **spends credits**. Without `--confirm`, the script only shows the size of the text: show it to the person and add `--confirm` after they agree.

To set the audio to the volume used on social media (needs `ffmpeg`):

    python scripts/volume.py narracao.mp3 --output narracao-volume.mp3

To measure defects in finished audio, without spending anything else, use `narrate.py --check-only`, explained in [checked-narration.md](checked-narration.md).
