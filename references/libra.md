# Libra

Eight free voices that run on the person's computer. They need no key, no internet and no Voice Studio, and have no daily limit. The [license](https://huggingface.co/Ekam/Libra-TTS) (Apache 2.0) allows commercial use.

| Male | Female |
|---|---|
| `omar`: deep | `nina`: warm |
| `jon`: clear | `sofia`: soft |
| `bob`: storyteller | `aliya`: full-bodied |
| `sam`: higher-pitched | `maya`: cozy |

All eight speak Portuguese, English, Spanish, French and Italian. The Portuguese and English samples are in [voices/libra](../voices/libra): the names end in `-pt` and `-en`.

## Prepare

    python scripts/verificar.py --para libra

If Libra is missing, ask for approval first: the download is 1.7 GB, only once.

    python scripts/libra.py baixar

If the internet drops, run it again: it continues where it stopped. Everything stays in `.storyvoz/libra`, in the person's folder. To uninstall, just delete that folder.

## Narrate

    python scripts/narrar_conferido.py roteiro.txt --libra omar --idioma en --saida narracao.mp3

Don't use `--confirmar`, which is only for Voice Studio. The check, the page to choose versions and redoing a single phrase work as in [checked-narration.md](checked-narration.md).

- **Time:** on an ordinary laptop, without using the graphics card, a 20-second video takes a few minutes. Say so first. For drafts, use `--rapido`.
- **English words** in the middle of Portuguese are the weak point. "Skill" is already corrected automatically. For others, teach the pronunciation in [pronunciation.md](pronunciation.md).
- **Long pauses** appear sometimes, more often in `omar` and `bob`. The check points them out, and another version of the phrase can be chosen.
