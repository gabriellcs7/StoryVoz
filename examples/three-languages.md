# Example: the same video in three languages (fictional café)

The commands in this example were really run, on an 8-second test video. The numbers are the ones that appeared. The result is in the [demo video](https://cdn.jsdelivr.net/gh/gabriellcs7/StoryVoz@main/examples/demo/demo.mp4).

**Request:** "I want this video of my café in English, Portuguese and Spanish, with the same voice."

**Use:** commercial. The choice is `nina`, from Libra: the same voice speaks all three languages, and the license allows commercial use.

**Approved versions,** one file per language, with one line per scene:

| Time | `en.txt` | `pt.txt` | `es.txt` |
|---|---|---|---|
| `[0:00.2]` | Something smells like cake! | Tem cheiro de bolo no ar! | ¡Huele a pastel! |
| `[0:02.6]` | Fresh carrot cake, every afternoon. | Bolo de cenoura, toda tarde. | Pastel de zanahoria, cada tarde. |
| `[0:05.3]` | Will you have a coffee with us? | Vem tomar um café com a gente? | ¿Te tomas un café con nosotros? |

**A translation that had to be shortened.** The first Spanish version of line 2 was "Pastel de zanahoria recién hecho, cada tarde.":

    python scripts/estimate_duration.py translations/es.txt --language es

    2. speech takes about 3.0s, 2.7s available  TOO LONG

Recorded, that line took 3.6 seconds. Without "recién hecho", it took 2.7 and fit.

**Record everything:**

    python scripts/narrate_batch.py translations --each-language --video video.mp4 --folder videos --libra nina

    Summary
    - en.mp4: ok
    - es.mp4: ok
    - pt.mp4: ok

Each video came out with its own `.srt` captions and the same 8 seconds.

**Deliver:** show the three videos. If the person doesn't speak Spanish, suggest that they show it to someone who does before publishing.
