---
name: storyvoz
description: Creates the AI voiceover for a video, from the script to the finished audio. Adapts the script, helps choose the voice (Libra, Google Gemini, Voice Studio or ElevenLabs), clones the person's own voice, checks the narration, puts the voice on a finished video and makes the captions. Use it when the person asks, in any language, for a voice, narrator, narration, voiceover, captions made from a narration, narrating a finished video or cloning their own voice, for Reels, Shorts, TikTok, YouTube or any other video.
---

# StoryVoz

**Always talk to the person in their own language,** in plain words: in Brazilian Portuguese with a Brazilian, in Spanish with a Spanish speaker, and so on. This skill is written in English only to have a single version. Translate everything the person will read: the questions and options below, the warnings, and what the scripts print. The `choose.html` page is also in English, so explain in the person's language how to use it, and keep answering in that language when they paste the request copied from it.

The script stays in the language of the narration.

**Always set `--language`** to the language of the narration (`en`, `pt`, `es`, `fr` or `it`) in the commands that show `--language en`. Without it, the scripts use Portuguese.

## Rules that always apply

- **You cannot hear the audio.** Choose from the information about each voice, use the check, and ask the person to listen before publishing.
- **Only clone a voice with authorization** from its owner. Don't help imitate someone else.
- **Before Voice Studio, ask the question in step 4.** Always, even if the person already asked for that tool or it is in their preferences.
- **Save files outside the skill folder:** drafts in the temporary folder, and the result where the person chooses.
- **No access to the person's computer** (AI in a browser or on a phone): do steps 1 and 2, then follow [references/browser.md](references/browser.md) instead of the others.
- **Finished video without narration:** also follow [references/finished-video.md](references/finished-video.md), which places each line on its scene.
- **More than one language:** follow [references/multiple-languages.md](references/multiple-languages.md), which narrates the same video in each one.
- **Blocked command:** some AI programs block the internet, Voice Studio (`127.0.0.1`) or the `.storyvoz` folder. Ask for the person's authorization and run it again before concluding that something is missing.
- Run the commands from the skill folder, with full paths in place of `script.txt` (the script) and the other names. If `python` doesn't exist, use `python3`.

## 1. Understand the video

First look at what is already saved, as explained in [references/preferences.md](references/preferences.md):

    python scripts/preferences.py show

Ask everything at once, and only what you don't know yet:

1. **Script or topic.**
2. **Platform and duration:** Reels, Shorts, TikTok or YouTube, and how many seconds.
3. **Audience and tone:** for example, cheerful, calm, serious or fun.
4. **Language and voice:** Portuguese, English, Spanish, French or Italian; female, male or their own. Where the voice comes from is decided in step 3.
5. **Commercial use:** does the video sell, promote or earn money? A personal profile can also have sponsored content, so ask.

## 2. Prepare the script

Adapt the text for speech, or write it from the topic, with [references/script.md](references/script.md), and choose the pace and type of voice with [references/platforms.md](references/platforms.md). Check the duration:

    python scripts/estimate_duration.py script.txt --pace normal --target 30

The paces are `slow`, `normal` and `fast`. `--target` is the desired duration in seconds: adjust and run it again until it fits. It is an estimate, less accurate outside Portuguese.

Look for words the voice may mispronounce, and suggest how to solve each one with [references/pronunciation.md](references/pronunciation.md):

    python scripts/hard_words.py script.txt --language en

Offer **three hook options** for the opening, following [references/hooks.md](references/hooks.md). Skip this if the person says the text is final.

Ask for approval of the text before generating any audio. The hook choice and the approval can go in the same message.

## 3. Ask which voice to use

Run `python scripts/bundled_voices.py` and `python scripts/libra.py`, which list the voices, with the tone and the audio file of each one. Offer the options and **wait for the choice**, unless the person has already said which one they want:

> How would you like the voice for your narration?
> 1. **The skill's default voices:** two female and two male, chosen for Portuguese. They use Voice Studio, a free program that takes up 5 to 10 GB. Non-commercial videos only.
> 2. **Libra:** four female and four male voices, free and unlimited, on your computer. It takes up 1.7 GB and can be used in commercial videos.
> 3. **Google Gemini:** Google voices over the internet, free with a daily limit. It needs a key, and Google uses the texts to improve its products.
> 4. **Create a voice in Voice Studio:** your own voice, or one you describe. Non-commercial videos only.
> 5. **ElevenLabs:** professional voices on the internet, with a paid subscription.

Along with the question, share the audio files of the default voices and of the Libra voices (they have samples in English and Portuguese), so the person can listen before deciding. If they already said female or male, show only those and suggest the one that matches the tone of the video.

| Choice | Path |
|---|---|
| Default voice | Step 4 |
| Libra | [references/libra.md](references/libra.md), then step 6 |
| Google Gemini | [references/gemini.md](references/gemini.md), then step 6 |
| Create in Voice Studio | Step 4 |
| ElevenLabs | [references/elevenlabs.md](references/elevenlabs.md), then step 6 |

Options 1 and 4 depend on Voice Studio: the default voices come with the skill, but it is the program that makes them speak the script.

**If the video is commercial**, don't use options 1 and 4, because of the model license. Offer only:

1. **Libra**, the free option with a license that allows commercial use.
2. **Google Gemini**, explaining what the terms say, as in [references/gemini.md](references/gemini.md).
3. **ElevenLabs**, on a paid plan that includes commercial use.
4. Recording the narration with their own voice, without AI.

Deliver the adapted script in any case.

## 4. Ask before using Voice Studio

Every time Voice Studio is chosen, before installing, opening, cloning or generating, ask and **wait for the answer**:

> Do you really want to use Voice Studio? It can take up a lot of space on your computer (5 to 10 GB), and it takes a little while to generate the voices.

Before asking, you may run `python scripts/check_setup.py --for voicestudio`, which only looks at the computer. If the program is already installed, ask anyway and mention that it is already there.

- **Yes:** ask which folder to save the narration in, if you don't know yet, go to step 5 and use `--confirm` in the commands. Without it, the scripts stop and show the question. If the person wants to know how long it takes: a 20-second video takes 2 to 5 minutes with a graphics card, and much longer without one.
- **No:** go back to the other options in step 3.

One answer covers the narration in progress, or the queue of scripts: don't repeat the question for each new version of the same video.

## 5. Narrate with Voice Studio

First see whether everything is ready on the computer:

    python scripts/check_setup.py --for voicestudio

If something is missing, explain in plain language what it is and how to install it, all at once. Only install or download it yourself if the person asks. If **OPEN** appears, ask the person to open Voice Studio and tell you when it has loaded. Run it again until **READY** appears.

Read [references/voicestudio.md](references/voicestudio.md): installation, license and troubleshooting. Use the voice chosen in step 3:

- **Default voice:** `--preset` with `young-female`, `bright-female` (higher-pitched), `young-male` or `adult-male`.
- **A voice described by the person:** follow [references/other-voices.md](references/other-voices.md).
- **Their own voice:** follow [references/clone-my-voice.md](references/clone-my-voice.md).

With the program open, generate the checked narration:

    python scripts/narrate.py script.txt --confirm --preset young-female --language en --output narration.mp3

The script records each phrase at least 3 times, measures defects and joins the best versions. See [references/checked-narration.md](references/checked-narration.md) to understand the result and what to install. If the pace is not normal, set `--pace`.

**More than one script:** follow [references/multiple-scripts.md](references/multiple-scripts.md), which narrates them all in sequence.

## 6. Deliver

- Show the file, say which phrases were marked **CHECK** and ask the person to listen.
- **Choosing by ear** (Libra and Voice Studio): offer the `choose.html` page, inside the `narration-phrases` folder. The person listens to the versions of each phrase and swaps any of them, without recording again.
- **No version was good:** redo only that phrase, with `--reuse` and `--redo`, as in [references/checked-narration.md](references/checked-narration.md).
- **Mispronounced word:** teach the pronunciation with [references/pronunciation.md](references/pronunciation.md) and use `--reuse`: only the phrases with that word are recorded again.
- **Captions**, if the person wants them, made from the final audio:

      python scripts/generate_captions.py script.txt --audio narration.mp3 --output captions.srt

  It needs `ffmpeg`. Without it, or without audio, use `--duration 30`. If the script or the audio changes, make them again. The times are approximate: ask the person to check them in the video editor.
- **Preferences:** offer to save the choices for the next videos, and save them only after a yes.
