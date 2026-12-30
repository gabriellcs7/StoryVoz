# ElevenLabs

The scripts run from the skill folder. The key comes from the `ELEVENLABS_API_KEY` environment variable: never ask the person to paste it into the chat. To find out whether it is already set, run `python scripts/verificar.py --para elevenlabs`.

## Search for voices

    python scripts/buscar_vozes.py --idioma en --genero female --saida vozes.json

- `--idioma`: `pt`, `en`, `es`, `fr` or `it`. For an accent, add `--local`, such as `en-US` or `es-MX`.
- If nothing comes back, repeat with `--local ""`.
- If there is no key or the search fails, point to the [voice library](https://elevenlabs.io/app/voice-library) with the filters to use. Don't make up voices.

Present the result as in [recommending-voices.md](recommending-voices.md).

## Listen side by side

Keep in `vozes.json` only the voices you are going to recommend and run:

    python scripts/pagina_comparativa.py vozes.json --saida vozes.html

## Generate the audio (only if the person asks)

    python scripts/gerar_audio.py roteiro.txt --voz VOICE_ID --saida narracao.mp3

This **spends credits**. Without `--confirmar`, the script only shows the size of the text: show it to the person and add `--confirmar` after they agree.

To set the audio to the volume used on social media (needs `ffmpeg`):

    python scripts/volume.py narracao.mp3 --saida narracao-volume.mp3

To measure defects in finished audio, without spending anything else, use `narrar_conferido.py --so-conferir`, explained in [checked-narration.md](checked-narration.md).
