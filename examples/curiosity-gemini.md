# Example: a curiosity Short with Google Gemini (fictional)

It shows the expected path. It was not recorded, because Gemini needs each person's own key.

**Request:** "I want to narrate a Short with a fun fact about honey. I don't want to install anything heavy."

**Use:** personal, not selling or earning money.

**Approved script:**
> Did you know honey almost never spoils? It has very little water, and that makes life hard for bacteria. Keep it tightly closed, away from moisture.

**Voice:** `Puck`, from Gemini: upbeat, and it takes up no space on the computer.

**Explain first,** and wait for the answer:

- In the free tier, Google uses the texts and audio to improve its products.
- There is a small daily limit.
- The person creates the key and stores it on their computer. It never goes in the chat.

**Check that everything is ready:**

    python scripts/verificar.py --para gemini

**Record,** after a yes:

    python scripts/gerar_audio.py roteiro.txt --ferramenta gemini --voz Puck --estilo "curious and upbeat" --confirmar --saida narracao.mp3

**Check the audio,** without using another recording:

    python scripts/narrar_conferido.py roteiro.txt --idioma en --so-conferir narracao.mp3

**Deliver:** show the audio, mention any defects found, and ask the person to listen. Each new recording uses the daily limit: ask before redoing it.
