# Narrating a finished video

Use it when the person sends a video without narration. Each line goes in at the time of its scene, and the picture doesn't change. The skill **doesn't cut the video or add music**.

## 1. Look at the scenes

Find out the duration and look at one frame per second:

    ffmpeg -i video.mp4 -vf "fps=1,scale=216:-1,tile=8x4" frames%d.png

Write down the second at which each scene starts. If you can't see images, ask the person for these times. Also ask whether someone already speaks in the video: two voices at once don't work.

## 2. Write the script with the times

One line per scene, with the time in brackets. It can have tenths, and everything on the line is spoken in one go:

    [0:00.3] Something smells like cake!
    [0:03] Fresh carrot cake, every afternoon.
    [0:07] Will you have a coffee with us?

Start each line a little after the scene appears, and use what is already written on the screen. See whether it fits:

    python scripts/estimate_duration.py script.txt

In another language, add `--language`. Shorten the lines marked **TOO LONG**. The last one isn't measured, because it depends on the length of the video: check it yourself. Then ask for approval of the text.

## 3. Record

Choose the voice as in step 3 of [SKILL.md](../SKILL.md). It works with Libra and Voice Studio, which record one line at a time:

    python scripts/narrate.py script.txt --libra nina --language en --output narration.mp3

`narration.mp3` is only for listening: the times are applied in the next step. Gemini and ElevenLabs record the whole text at once, so they can't be used here. With them, deliver the audio for the person to place in their editor.

## 4. Put it on the video

    python scripts/place_on_video.py video.mp4 script.txt narration.mp3 --output narrated-video.mp4 --captions captions.srt

- The original is not changed. Its sound gets lower during the lines; to remove it, use `--mute-original`.
- **If a line doesn't fit,** the video is not created, and the script says which one and by how much. Sometimes another recorded version fits, and it points out which.
- To change only the times, edit the script and run this step again, without recording anything.
- To change a line, use `--reuse`, as in [checked-narration.md](checked-narration.md).
- `--captions` is optional. If the video already has the text on the screen, it may not be needed.

Ask the person to watch the whole result before publishing.
