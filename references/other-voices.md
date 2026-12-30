# Another voice in Voice Studio

The question in step 4 of [SKILL.md](../SKILL.md) comes first.

## 1. Describe the voice

Ask how the person imagines the voice and turn it into these terms, separated by commas:

| What the person asks for | Term |
|---|---|
| woman or man | `female`, `male` |
| young or middle-aged | `young adult`, `middle-aged` |
| deep, medium or high voice | `low pitch`, `moderate pitch`, `high pitch` |

## 2. Generate short options

Save two or three sentences from the script in `sample.txt`, 5 to 15 seconds of speech:

    python scripts/generate_audio.py sample.txt --tool voicestudio --confirm --language en --description "male, middle-aged, low pitch" --variations 3 --output option.mp3

Ask the person to listen to `option-1`, `option-2` and `option-3`. If they don't like any, change the description or add `--seed 10`.

## 3. Narrate with the chosen one

    python scripts/narrate.py script.txt --confirm --language en --sample option-2.mp3 --sample-text sample.txt --output narration.mp3

The whole narration imitates the chosen option. Keep both sample files: they can be used for the next videos.

If the person already has a voice profile in the program, use `--voice "profile name"` instead of the sample. Only accept as a sample a voice created here, the person's own, or one whose owner gave authorization ([voice-cloning.md](voice-cloning.md)).
