# Preferences

They keep what repeats from one video to the next, in `.storyvoz/preferences.json`, in the person's folder on their computer. Nothing goes to the internet.

    python scripts/preferences.py show
    python scripts/preferences.py save voice=nina tone=cheerful platform=Reels duration=30
    python scripts/preferences.py forget tone

`show` lists them, `save` stores them and `forget` deletes them. `forget` without any field deletes everything.

| Field | Accepts |
|---|---|
| `tool` | `libra`, `gemini`, `voicestudio`, `elevenlabs` |
| `voice` | a default voice (`young-female`), Libra (`omar`), Gemini (`Puck`), a Voice Studio profile or an ElevenLabs ID |
| `language` | `pt`, `en`, `es`, `fr`, `it` |
| `platform` | free text |
| `duration` | seconds |
| `tone` | free text |
| `pace` | `slow`, `normal`, `fast` |
| `audience` | free text |
| `commercial` | `yes`, `no` |

## How to use them

- **At the start**, sum up what is saved in one sentence and ask only what is missing: "I'll use your voice, in a cheerful tone, for a 30-second Reel. What's the topic?"
- **What the person asks for now matters more** than the preference. If they want another voice this time, use it and don't change what is saved.
- **Commercial use:** if "no" is saved, but the video seems to sell or promote something, ask again. That changes the license.
- **The Voice Studio question is still required**, even with the tool saved.

## When to save

After delivering, if there are no preferences yet or something changed, offer: "Would you like me to save these choices for your next videos?" Save only after a yes, and only what the person chose. Never save passwords, keys or personal data.
