# The same video in several languages

For when the person wants one version of the video for each language, with its own voice and captions. It works with Portuguese, English, Spanish, French and Italian.

## 1. Translate

Start from the approved script, with the times, as in [finished-video.md](finished-video.md). Save each version in a folder of its own, named after the language: `en.txt`, `pt.txt`, `es.txt`, `fr.txt`, `it.txt`.

- **Translate the idea, not word by word.** It has to sound like someone from that place talking. Adapt expressions, and units of measure if they matter.
- **One line per scene, in the same order.** The times are usually the same.
- **Shorten to fit.** Spanish, French and Italian tend to come out longer than English.
- Keep brand names. Look for hard words in each language with [pronunciation.md](pronunciation.md), and teach them with `--language`.
- Don't make up information that isn't in the original.

Check each version before showing it, and shorten the lines marked `TOO LONG`:

    python scripts/estimate_duration.py translations/es.txt --language es

Show all the versions side by side and ask for approval. Suggest that someone who speaks each language read it: you may miss something that sounds odd.

**Text on the screen isn't translated:** the picture stays the same. Say so if there is any.

## 2. Record

Libra's voices speak all five languages, so the same voice can be in every version:

    python scripts/narrate_batch.py translations --each-language --video video.mp4 --folder videos --libra omar

- Before recording, it stops if a version has a missing scene or a line well over its time. One that is only a little over is recorded, and may not fit.
- For each language it saves the video (`en.mp4`), the captions (`en.srt`) and the audio (`en.mp3`), with the page to choose versions in `en-phrases`.
- `--mute-original` removes the sound of the original video. Use it if someone already speaks in it.
- Without `--video`, it only records the audio of each language.

With Voice Studio, ask its question first and use `--confirm` with `--preset` or `--voice` in place of `--libra`. In languages other than Portuguese, the default voices change timbre: see [voicestudio.md](voicestudio.md).

**If a line didn't fit,** the script says which one. Shorten it in the `.txt` and run the same command: it records only that line, keeps the rest and finishes that video. The previous audio stays as `en-previous.mp3`.

## 3. Deliver

Show the videos, point out the phrases to **CHECK** in each language and ask the person to watch them all. In a language they don't speak, suggest that they show it to someone who does before publishing.

To change a version or redo a phrase of one language, use `--reuse` as in [checked-narration.md](checked-narration.md), and then [finished-video.md](finished-video.md) to put it on the video.
