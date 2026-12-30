# Example: narrating a finished video with Libra (fictional café)

The commands in this example were really run, on a 10-second test video. The numbers are the ones that appeared.

**Request:** "This is my café's video, without narration. Add a female voice, in a welcoming tone."

**Use:** commercial. Voice Studio is out. The choice is `nina`, from Libra: a warm voice, with a license that allows commercial use.

**Script with the times,** one line per scene:

    [0:00.3] Something smells like cake!
    [0:03] Fresh carrot cake, every afternoon.
    [0:07] Will you have a coffee with us?

**Check that it fits,** before asking for approval:

    python scripts/estimar_duracao.py roteiro.txt

    1. speech takes about 1.5s, 2.7s available
    2. speech takes about 2.3s, 4.0s available
    3. speech takes about 1.7s, until the end of the video

Once recorded, the lines took 1.6, 2.2 and 1.6 seconds. The estimate can be a little off: leave some room.

**Record:**

    python scripts/narrar_conferido.py roteiro.txt --libra nina --idioma en --saida narracao.mp3

    ok       1. Something smells like cake!
    ok       2. Fresh carrot cake, every afternoon.
    ok       3. Will you have a coffee with us?

**Put it on the video:**

    python scripts/colocar_no_video.py video.mp4 roteiro.txt narracao.mp3 --saida video-narrado.mp4 --legendas legendas.srt

The new video kept the same 10 seconds and the same picture.

**Deliver:** show the video, offer the page to choose versions, and ask the person to watch it to the end before publishing.
