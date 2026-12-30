# In a browser or on a phone

Here you can't reach the person's computer, so you **can't record the narration**. Say so right at the start, and never suggest that audio was generated. What you can deliver: script, hooks, duration, voice suggestions and captions.

## Script

Do steps 1 and 2 of [SKILL.md](../SKILL.md), without looking up preferences. If you can run code, `estimate_duration.py`, `hard_words.py` and `generate_captions.py` work without internet. If you can't, divide the number of words by 2.5 (normal pace) to get the seconds, and say that it is an approximation.

## Voice

Offer the paths and point out the one that suits the video:

1. **Install StoryVoz on the computer:** it unlocks the free Libra voices, the check and synced captions. The steps are at https://github.com/gabriellcs7/StoryVoz/blob/main/INSTALL.md
2. **Google AI Studio:** the person pastes the script at https://aistudio.google.com/generate-speech and downloads the audio. Suggest a voice from [gemini.md](gemini.md) and a tone instruction. First explain what that guide says about the use of the texts and commercial use.
3. **ElevenLabs website:** the person searches at https://elevenlabs.io/app/voice-library. Give the filters to use and the notes in [recommending-voices.md](recommending-voices.md). Don't make up voice names.
4. **Record with their own voice,** without AI.

Deliver the narration text in a separate block, ready to copy, with only what should be spoken.

## Captions

Once the audio is ready, ask how many seconds it has:

    python scripts/generate_captions.py script.txt --duration 30 --output captions.srt

The times are approximate: ask the person to check them in the video editor.
