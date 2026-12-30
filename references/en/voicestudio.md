# Voice Studio: the option without a subscription

[Voice Studio](https://github.com/debpalash/VoiceStudio) is a third-party, open-source program that generates and clones voices on the computer itself, with no account needed. The default model speaks the skill's five languages.

Information checked on 2026-12-26; confirm that it still applies.

## Before anything else

1. **Ask the question in step 4 of [guide.md](guide.md)** and wait for the answer. The program with its models took up about 8 GB on a Windows computer.
2. **Explain the license**, below.

## License

The program's license (AGPL-3.0) **doesn't cover the voice models**. Each model has its own.

- The default model, OmniVoice, is **non-commercial** (CC-BY-NC). It can't be used for ads, promoting a business or monetized videos, not even with the person's own voice.
- For commercial use, the person has to check the model's license in the program's Model Manager. The [project's inventory](https://github.com/debpalash/VoiceStudio/blob/main/docs/licensing/model-inventory.md) didn't mark any as cleared.

## Installation

The person installs it themselves, from the [releases page](https://github.com/debpalash/VoiceStudio/releases). Don't run installers for them without a clear request.

- On Windows, the installer **is not signed**, and the system shows a security warning. Explain this first.
- The first time, the program downloads the voice models from the internet.
- It is much faster with a graphics card. It also works with only the processor.

The scripts talk to the open program, on the same computer (port 3900).

## Default voices

They come with the skill, in the [vozes](../../vozes/LEIA-ME.md) folder, and were chosen by ear, in Portuguese, by the skill's author. `narrar_conferido.py` uses their audio as a reference in every phrase, so the timbre doesn't change in the middle of the narration.

They speak Portuguese. In another language, the script first records a sample in that language, to avoid carrying the accent over: the timbre changes and **has not been through a listening test**. Ask the person to listen carefully.

## If the voice sounds robotic

1. **Check the language** in `--idioma`.
2. **Use a reference voice that is a native speaker** of the narration's language, because the model imitates the reference: [outras-vozes.md](outras-vozes.md) or [clonar-minha-voz.md](clonar-minha-voz.md).
3. **Adjust the text:** short sentences and punctuation at the pauses.
4. **Try more times** with `--tentativas 5`.

If nothing works, say that the model has limits and compare it with Libra or ElevenLabs.
