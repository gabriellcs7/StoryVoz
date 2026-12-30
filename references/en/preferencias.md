# Preferences

They keep what repeats from one video to the next, in `.storyvoz/preferencias.json`, in the person's folder on their computer. Nothing goes to the internet.

    python scripts/preferencias.py mostrar
    python scripts/preferencias.py guardar voz=nina tom=cheerful plataforma=Reels duracao=30
    python scripts/preferencias.py esquecer tom

`mostrar` shows them, `guardar` saves and `esquecer` deletes. `esquecer` without any field deletes everything.

| Field | Meaning | Accepts |
|---|---|---|
| `ferramenta` | tool | `libra`, `gemini`, `voicestudio`, `elevenlabs` |
| `voz` | voice | a default voice (`feminina-jovem`), Libra (`omar`), Gemini (`Puck`), a Voice Studio profile or an ElevenLabs ID |
| `idioma` | language | `pt`, `en`, `es`, `fr`, `it` |
| `plataforma` | platform | free text |
| `duracao` | duration | seconds |
| `tom` | tone | free text |
| `ritmo` | pace | `lento`, `normal`, `rapido` |
| `publico` | audience | free text |
| `comercial` | commercial use | `sim` (yes), `nao` (no) |

## How to use them

- **At the start**, sum up what is saved in one sentence and ask only what is missing: "I'll use your voice, in a cheerful tone, for a 30-second Reel. What's the topic?"
- **What the person asks for now matters more** than the preference. If they want another voice this time, use it and don't change what is saved.
- **Commercial use:** if "no" is saved, but the video seems to sell or promote something, ask again. That changes the license.
- **The Voice Studio question is still required**, even with the tool saved.

## When to save

After delivering, if there are no preferences yet or something changed, offer: "Would you like me to save these choices for your next videos?" Save only after a yes, and only what the person chose. Never save passwords, keys or personal data.
