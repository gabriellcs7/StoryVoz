# Pronunciation dictionary

Use it when the voice mispronounces a name, an acronym or a word.

    python scripts/pronunciation.py adicionar "Nguyen" "Win"
    python scripts/pronunciation.py listar
    python scripts/pronunciation.py remover "Nguyen"

`adicionar` adds, `listar` lists and `remover` removes.

- `narrate.py` and `generate_audio.py` apply the dictionary on their own.
- With Libra, in Portuguese, "skill" is already corrected. If the person teaches another form, theirs is used.
- The script and the captions keep the correct spelling.
- Write it the way a reader of the narration's language would say it. Generate the audio again, ask the person to listen and adjust if needed.
- The dictionary is in `.storyvoz/pronuncia.json`, in the person's folder, and applies to all their videos, in any language.
