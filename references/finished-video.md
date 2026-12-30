# Narrating a finished video

Use it when the person sends a video without narration. Each line goes in at the time of its scene, and the picture doesn't change. The skill **doesn't cut the video or add music**.

## 1. Look at the scenes

Find out the duration and look at one frame per second:

    ffmpeg -i video.mp4 -vf "fps=1,scale=216:-1,tile=8x4" quadros%d.png

Write down the second at which each scene starts. If you can't see images, ask the person for these times. Also ask whether someone already speaks in the video: two voices at once don't work.

## 2. Write the script with the times

One line per scene, with the time in brackets. It can have tenths, and everything on the line is spoken in one go:

    [0:00.3] Something smells like cake!
    [0:03] Fresh carrot cake, every afternoon.
    [0:07] Will you have a coffee with us?

Start each line a little after the scene appears, and use what is already written on the screen. See whether it fits:

    python scripts/estimar_duracao.py roteiro.txt

Shorten the lines marked **TOO LONG**. The last one isn't measured, because it depends on the length of the video: check it yourself. Then ask for approval of the text.

## 3. Record

Choose the voice as in step 3 of [SKILL.md](../SKILL.md). It works with Libra and Voice Studio, which record one line at a time:

    python scripts/narrar_conferido.py roteiro.txt --libra nina --idioma en --saida narracao.mp3

`narracao.mp3` is only for listening: the times are applied in the next step. Gemini and ElevenLabs record the whole text at once, so they can't be used here. With them, deliver the audio for the person to place in their editor.

## 4. Put it on the video

    python scripts/colocar_no_video.py video.mp4 roteiro.txt narracao.mp3 --saida video-narrado.mp4 --legendas legendas.srt

- The original is not changed. Its sound gets lower during the lines; to remove it, use `--sem-som-original`.
- **If a line doesn't fit,** the video is not created, and the script says which one and by how much. Sometimes another recorded version fits, and it points out which.
- To change only the times, edit the script and run this step again, without recording anything.
- To change a line, use `--aproveitar`, as in [checked-narration.md](checked-narration.md).
- `--legendas` is optional. If the video already has the text on the screen, it may not be needed.

Ask the person to watch the whole result before publishing.
