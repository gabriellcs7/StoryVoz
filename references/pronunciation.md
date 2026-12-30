# Pronunciation

## Before recording: hard words

    python scripts/hard_words.py script.txt --language pt

It lists foreign words, acronyms, links and tags that the voice may get wrong. It goes by spelling, so also look yourself for names it may have missed. `narrate.py` shows the same list before recording, and the check requires each of these words to be recognized.

For each word, use the spelling a reader of the narration's language would pronounce correctly, such as "íster ég" for "easter egg" in Portuguese. In doubt, write two or three spellings, one per line inside a short sentence, record them with `narrate.py` and the chosen voice, and ask the person to pick by ear. Then teach the one they chose.

- **Acronyms:** ask whether they are read letter by letter or as a word.
- **Links and tags:** write them the way they should be spoken, or leave them only on the screen.
- **Nothing to teach?** Many voices already know common words. Record normally and listen closely to those phrases.

## The dictionary

    python scripts/pronunciation.py add "Nguyen" "Win"
    python scripts/pronunciation.py add "easter egg" "íster ég" --language pt
    python scripts/pronunciation.py list
    python scripts/pronunciation.py remove "Nguyen"

- `narrate.py` and `generate_audio.py` apply the dictionary on their own.
- With Libra, in Portuguese, "skill" is already corrected. If the person teaches another form, theirs is used.
- The script and the captions keep the correct spelling.
- After teaching a word, generate the audio again, ask the person to listen and adjust if needed.
- The dictionary is in `.storyvoz/pronunciation.json`, in the person's folder, and applies to all their videos.
- With `--language`, the word applies only to narrations in that language. Use it for every spelling that imitates another language: "íster ég" helps a Portuguese voice and spoils an English one.
