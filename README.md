# StoryVoz

[![Tests](https://github.com/gabriellcs7/StoryVoz/actions/workflows/tests.yml/badge.svg)](https://github.com/gabriellcs7/StoryVoz/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Standard](https://img.shields.io/badge/Standard-Agent%20Skills-181717)
![License](https://img.shields.io/badge/License-MIT-yellow)

StoryVoz is an [Agent Skill](https://agentskills.io) that guides AI assistants through creating video voiceovers — from script adaptation and voice selection to verified AI narration and `.srt` subtitles — for Reels, Shorts, TikTok, YouTube, and other video formats.

It works with **ChatGPT (Codex)**, **Claude (Code & Web)**, **Gemini (CLI & Web)**, **Antigravity**, **Cursor**, **GitHub Copilot**, **Windsurf (Devin Desktop)**, **OpenCode**, and other assistants that support Agent Skills.

Supported narration languages: **Portuguese**, **English**, **Spanish**, **French**, and **Italian**.

> **Language note:** Everything in this repository is in English, but the assistant talks to you in your own language: Brazilians get Portuguese, for example. The narration keeps the language of your script.

<div align="center">
  <video src="https://github.com/user-attachments/assets/78809220-f7ec-4d74-bd6e-db629db8592e" width="70%" poster=""> </video>
</div>

---

## Before and After

[![A phone showing the café video, next to the list of languages: original, English, Portuguese and Spanish](examples/demo/preview.png)](https://cdn.jsdelivr.net/gh/gabriellcs7/StoryVoz@main/examples/demo/demo.mp4)

**[Watch with sound (28 seconds)](https://cdn.jsdelivr.net/gh/gabriellcs7/StoryVoz@main/examples/demo/demo.mp4):** first the original clip, with no narration, then the same clip in English, Portuguese and Spanish. The narrations and captions were made by StoryVoz with `nina`, a free Libra voice that runs on your computer. See [how it was made](examples/three-languages.md).

## What It Does

- **Script adaptation & hooks:** Rewrites text for natural speech, suggests three opening hooks, and estimates spoken duration against your target length (`slow`, `normal`, or `fast` pacing).
- **Bundled sample voices:** Ships with 4 Portuguese reference voices (2 female, 2 male) [picked by ear](voices/README.md) for non-commercial use through Voice Studio.
- **Commercial-safe local voices (Libra):** Includes 8 voices (4 female, 4 male) from [Libra-TTS](references/libra.md) that run locally with no API key, no daily cap, and an Apache 2.0 license. Samples in Portuguese and English are included in [`voices/libra/`](voices/libra).
- **Google Gemini voices:** Supports cloud TTS via Google's Gemini API, with a limited free tier and tone/pacing instructions.
- **ElevenLabs voice discovery:** Searches ElevenLabs voices by language, accent, and gender, and generates a side-by-side HTML comparison page (`voices.html`) to listen before spending credits.
- **Quality-checked narration:** With Libra or Voice Studio, generates multiple takes per sentence (3 by default, up to 6 if none pass), transcribes them with `faster-whisper`, checks for pronunciation mismatches, mid-sentence stutters, long pauses, unclear words, questions that sound like statements, and pacing issues, then stitches the best takes together.
- **Voiceover for a finished video:** Reads scene times such as `[0:03]` from the script, records one line per scene, warns when a line doesn't fit, lowers the original sound while the voice speaks, and saves a new video without re-encoding the picture (`place_on_video.py`). It doesn't cut footage or add music.
- **One video, several languages:** Takes one translated script per language (`en.txt`, `es.txt`…) and produces a narrated video, captions, and audio for each one, with the same voice (`narrate_batch.py --each-language --video`).
- **Pick by ear:** Generates an interactive `choose.html` page inside the `narration-phrases` folder so you can audition every take of each sentence and swap favorites without regenerating audio.
- **Single-sentence retakes:** Re-records only specific sentences (`--redo`) or any line whose text or pronunciation changed (`--reuse`), preserving the rest of the narration.
- **Your own voice (with consent):** Walks you through recording a 10–20 second sample, creates a local Voice Studio profile only after explicit authorization, and narrates with it.
- **Batch series narration:** Processes a folder of `.txt` scripts sequentially (`narrate_batch.py`), estimates remaining time, skips failures without stopping the queue, and resumes from where it left off if interrupted.
- **Loudness normalization:** Levels final audio near **-14 LUFS** (the common social media target) using `ffmpeg` with peak limiting.
- **Pronunciation dictionary:** Stores custom spoken forms for names, acronyms, and loanwords in `~/.storyvoz/pronunciation.json` while keeping the script and subtitles spelled correctly.
- **Hard-word warnings:** Lists foreign words, acronyms, links, and tags the voice may mispronounce before anything is recorded (`hard_words.py`), and the verifier flags any of them it can't recognize in the recording.
- **Local preferences:** Optionally remembers your preferred voice, tone, platform, duration, language, and commercial flag in `~/.storyvoz/preferences.json` — strictly on your computer.
- **Subtitles:** Generates `.srt` caption files synced to the final audio via `ffmpeg` (or estimated from a target duration when no audio file is available).

---

## How the Workflow Works

When triggered (for example: *"help me make a voiceover for my Reel"*), the assistant follows six steps defined in [`SKILL.md`](SKILL.md):

1. **Understand the video** — Loads saved preferences (if any) and asks only what's missing: script/topic, platform & duration, audience & tone, language & voice preference, and whether the video is commercial.
2. **Prepare the script** — Adapts the copy for speech, estimates duration against the target, proposes three hook options, and asks for approval before generating any audio.
3. **Choose a voice** — Lists bundled and Libra voices with audio previews, presents eligible options (filtering out non-commercial tools for commercial videos), and waits for your choice.
4. **Confirm Voice Studio (when selected)** — Always asks for explicit confirmation before installing, opening, cloning, or generating with Voice Studio, explaining its 5–10 GB footprint and generation time.
5. **Generate & verify** — Runs `check_setup.py` to confirm prerequisites, then generates multi-take narration with Libra or Voice Studio (or single-take narration with Gemini/ElevenLabs).
6. **Deliver & refine** — Reports any sentences flagged `CHECK`, points you to `choose.html` to audition takes, handles targeted retakes or pronunciation fixes, creates `.srt` subtitles if requested, and offers to save preferences.

See the worked examples: a [café Reel script](examples/cafe-reel.md), a [finished video narrated with Libra](examples/cafe-video-libra.md), the [same video in three languages](examples/three-languages.md), a [Short with Google Gemini](examples/curiosity-gemini.md), and [your own voice](examples/own-voice.md).

---

## Choosing a Voice

| | Libra | Google Gemini | Voice Studio | ElevenLabs |
|---|---|---|---|---|
| **Cost** | Free | Free (limited daily quota) | Free | Paid plan required for API library access |
| **API key** | Not required | Required (`GEMINI_API_KEY`) | Not required | Required (`ELEVENLABS_API_KEY`) |
| **Where it runs** | Locally on your computer | Cloud (Google API) | Locally on your computer | Cloud (ElevenLabs API) |
| **Disk space** | 1.7 GB (one-time download) | None | ~5–10 GB | None |
| **Clone your own voice** | No | No (via this skill) | Yes | No (via this skill) |
| **Commercial use** | Yes (Apache 2.0) | Check [Gemini API Terms](https://ai.google.dev/gemini-api/terms) | No (with the default OmniVoice model) | Depends on your plan |

> **Notes:**
> - On Gemini's **free tier**, Google uses submitted text and audio to improve its products. Do not send confidential scripts.
> - **Voice Studio** is large and slower than cloud options; the skill always asks for confirmation before using it.

### Bundled & Recommended Voices

<details>
<summary><strong>Libra (8 local voices, commercial-safe, Apache 2.0)</strong></summary>

All 8 voices speak Portuguese, English, Spanish, French, and Italian. Preview clips in Portuguese and English are in [`voices/libra/`](voices/libra).

| Male | Profile | Female | Profile |
|---|---|---|---|
| `omar` | Deep | `nina` | Warm |
| `jon` | Clear | `sofia` | Soft |
| `bob` | Storyteller | `aliya` | Full-bodied |
| `sam` | Higher pitch | `maya` | Cozy |

*Tip:* `omar` and `bob` occasionally insert longer pauses; the verifier flags them so you can pick another take. English words inside Portuguese text can be tricky (`skill`/`skills` are auto-corrected in Portuguese; use the pronunciation dictionary for others).
</details>

<details>
<summary><strong>Google Gemini (8 highlighted voices, cloud)</strong></summary>

All voices are multilingual and auto-detect the script language. See the [official Gemini voice list](https://ai.google.dev/gemini-api/docs/speech-generation#voices) for more options.

| Male | Profile | Female | Profile |
|---|---|---|---|
| `Puck` | Upbeat | `Sulafat` | Warm |
| `Charon` | Informative | `Kore` | Firm |
| `Achird` | Friendly | `Leda` | Youthful |
| `Iapetus` | Clear | `Laomedeia` | Upbeat |
</details>

<details>
<summary><strong>Bundled StoryVoz Samples (4 Portuguese voices, non-commercial, via Voice Studio)</strong></summary>

Generated with OmniVoice (`CC-BY-NC`) — no real person's recording was used. Full details in [`voices/README.md`](voices/README.md).

| Voice ID | Best for | Sample |
|---|---|---|
| `young-female` | Light, approachable tone | [young-female.wav](voices/young-female.wav) |
| `bright-female` | Bright, energetic tone | [bright-female.wav](voices/bright-female.wav) |
| `young-male` | Casual, conversational | [young-male.wav](voices/young-male.wav) |
| `adult-male` | Serious, explanatory tone | [adult-male.wav](voices/adult-male.wav) |
</details>

---

## Installation

Capabilities depend on where you run the assistant:

| Capability | Desktop / CLI | Browser / Mobile |
|---|---|---|
| Script adaptation, hooks, duration estimate | Yes | Yes |
| Voice recommendations | Yes | Yes |
| Record & verify narration | Yes | No |
| Subtitles (`.srt`) | Synced to audio | Approximate timing |

### Desktop & CLI

Requires [Git](https://git-scm.com/downloads) and [Python](https://www.python.org/downloads/) 3.10+.

| Assistant | Install command |
|---|---|
| Codex, Antigravity, Gemini CLI, Cursor, GitHub Copilot, Windsurf (Devin Desktop), OpenCode | `git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.agents/skills/storyvoz"` |
| Claude Code (and Claude desktop Code tab) | `git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.claude/skills/storyvoz"` |
| Antigravity IDE (fallback if the first path isn't detected) | `git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.gemini/config/skills/storyvoz"` |

Restart your assistant after installing, then open a new conversation and say: *"help me create a voiceover for my Reel"* (or explicitly mention *"use the storyvoz skill"*).

To update later (adjust the path if you installed elsewhere):

```bash
git -C "$HOME/.agents/skills/storyvoz" pull
```

### Browser & Mobile

Download the lightweight **[storyvoz.zip](https://github.com/gabriellcs7/StoryVoz/releases/download/navegador/storyvoz.zip)** package from Releases. It excludes audio files (which Gemini rejects) and contains only the guides and the scripts that work offline (script timing and subtitles).

- **ChatGPT:** Plugins → Skills → Add → Upload from your computer *(Business, Enterprise, Healthcare, and Edu plans)*. On personal plans, attach `storyvoz.zip` to the chat and ask it to follow `SKILL.md`.
- **Gemini:** Customize → Skills → Create → Upload *(18+)*. If the zip isn't accepted, extract it and upload the `storyvoz` folder.
- **Claude:** Plugins → Add → Upload plugin *(with code execution enabled, available on all plans)*.

See [`INSTALL.md`](INSTALL.md) for full per-tool instructions and troubleshooting.

---

## Requirements & Environment Check

Run the built-in diagnostic script from the skill folder to see what's ready and what's missing:

```bash
python scripts/check_setup.py
# Or check a specific backend:
python scripts/check_setup.py --for libra
python scripts/check_setup.py --for gemini
python scripts/check_setup.py --for voicestudio
python scripts/check_setup.py --for elevenlabs
```

| Goal | What to install / configure |
|---|---|
| Script timing & approximate `.srt` subtitles | Python 3.10+ (standard library only) |
| Synced `.srt` subtitles, MP3 output & loudness leveling | [ffmpeg](https://ffmpeg.org/download.html) (includes `ffprobe`) |
| Quality-checked narration | `ffmpeg`, `pip install faster-whisper`, and a ~500 MB transcription model |
| Libra local voices | `ffmpeg`, `faster-whisper`, and the 1.7 GB Libra model (`python scripts/libra.py download`, downloaded only after confirmation) |
| Google Gemini voices | `ffmpeg` and a [Google AI Studio API key](https://aistudio.google.com/apikey) in the `GEMINI_API_KEY` environment variable |
| ElevenLabs voices | An [ElevenLabs API key](https://elevenlabs.io/app/developers/api-keys) in the `ELEVENLABS_API_KEY` environment variable |
| Bundled voices & voice cloning | [Voice Studio](https://github.com/debpalash/VoiceStudio) running locally on port `3900` |

> **Never paste API keys into the chat.** Set `GEMINI_API_KEY` or `ELEVENLABS_API_KEY` as environment variables on your system and restart your AI client.

---

## Quick Script Reference

Run commands from the StoryVoz folder (use `python3` if `python` isn't available). Use full paths for files stored outside the skill directory. Narration defaults to Portuguese (`--language pt`), so set `--language` to the language of your script.

```bash
# Estimate script duration (pacing: slow=130 wpm, normal=150 wpm, fast=170 wpm)
python scripts/estimate_duration.py script.txt --pace normal --target 30

# List bundled reference voices and Libra voices
python scripts/bundled_voices.py
python scripts/libra.py

# Download Libra model (1.7 GB, resumable, stored in ~/.storyvoz/libra)
python scripts/libra.py download

# Narrate and verify with Libra (no API key, no --confirm needed)
python scripts/narrate.py script.txt --libra omar --language en --output narration.mp3

# Narrate and verify with Voice Studio (--confirm required after user consent)
python scripts/narrate.py script.txt --confirm --preset young-female --language en --output narration.mp3

# Swap specific sentence takes after listening to narration-phrases/choose.html
python scripts/narrate.py script.txt --reuse narration.mp3 --choose 2:3 5:1 --output narration-2.mp3

# Re-record only specific sentences (or changed lines)
python scripts/narrate.py script.txt --confirm --reuse narration.mp3 --redo 3 5 --output narration-2.mp3

# Narrate with Google Gemini (single take to preserve daily quota)
python scripts/generate_audio.py script.txt --tool gemini --voice Puck --style "warm and cheerful" --confirm --output narration.mp3

# Search ElevenLabs voices and build a comparison HTML page
python scripts/search_voices.py --language pt --gender female --output voices.json
python scripts/comparison_page.py voices.json --output voices.html

# Narrate with ElevenLabs (spends credits; omit --confirm first to preview text length)
python scripts/generate_audio.py script.txt --voice VOICE_ID --confirm --output narration.mp3

# Check an existing audio file without regenerating anything
python scripts/narrate.py script.txt --language en --check-only narration.mp3

# Normalize volume to -14 LUFS
python scripts/volume.py narration.mp3 --output narration-leveled.mp3

# Put a narration on a finished video (script lines start with a time, like "[0:03] Hello.")
python scripts/place_on_video.py video.mp4 script.txt narration.mp3 --output video-narrated.mp4 --captions captions.srt

# Generate .srt subtitles (synced to audio, or estimated with --duration)
python scripts/generate_captions.py script.txt --audio narration.mp3 --output captions.srt
python scripts/generate_captions.py script.txt --duration 30 --output captions.srt

# Clone your own voice in Voice Studio (requires explicit consent)
python scripts/clone_voice.py "recording.wav" --name "My Voice" --language en --authorized --confirm

# Narrate a batch folder of .txt scripts sequentially (Libra or Voice Studio)
python scripts/narrate_batch.py scripts_folder --folder narrations --libra omar --language en

# Narrate the same video in several languages (translations/en.txt, translations/es.txt...)
python scripts/narrate_batch.py translations --each-language --video video.mp4 --folder videos --libra omar

# Find words the voice may mispronounce, before recording
python scripts/hard_words.py script.txt --language en

# Manage pronunciation dictionary (~/.storyvoz/pronunciation.json)
python scripts/pronunciation.py add "Story Voz" "Stóri Vóz"
python scripts/pronunciation.py add "easter egg" "íster ég" --language pt
python scripts/pronunciation.py list
python scripts/pronunciation.py remove "Story Voz"

# Manage local preferences (~/.storyvoz/preferences.json)
python scripts/preferences.py show
python scripts/preferences.py save voice=omar platform=Reels duration=30
python scripts/preferences.py forget tone
```

---

## Repository Structure

```text
StoryVoz/
├── .github/workflows/
│   └── tests.yml               # CI matrix (Ubuntu & Windows, Python 3.10 & 3.x) + browser zip release
├── examples/
│   ├── cafe-reel.md           # Worked example: commercial coffee shop Reel
│   ├── cafe-video-libra.md    # Worked example: finished video narrated with Libra
│   ├── curiosity-gemini.md    # Worked example: Short narrated with Google Gemini
│   ├── own-voice.md           # Worked example: cloning your own voice
│   ├── three-languages.md     # Worked example: the same video in three languages
│   └── demo/                  # Before-and-after video shown above
├── references/                 # 18 focused guides read on demand by the AI assistant
│   ├── browser.md             # Browser / mobile fallback workflow
│   ├── checked-narration.md   # Verification, picking takes & retakes
│   ├── clone-my-voice.md      # Recording & cloning workflow
│   ├── elevenlabs.md          # Searching, comparing & generating with ElevenLabs
│   ├── finished-video.md      # Adding a voiceover to a finished video
│   ├── gemini.md              # Google Gemini setup, limits & voices
│   ├── hooks.md               # Opening hook patterns
│   ├── libra.md               # Libra-TTS setup, voices & caveats
│   ├── multiple-languages.md  # The same video in several languages
│   ├── multiple-scripts.md    # Batch narration workflow
│   ├── other-voices.md        # Describing custom voices in Voice Studio
│   ├── platforms.md           # Tone & pacing by platform
│   ├── preferences.md         # Local preference persistence rules
│   ├── pronunciation.md       # Custom pronunciation dictionary guide
│   ├── recommending-voices.md # How to present voice recommendations
│   ├── script.md              # Writing & adapting scripts for speech
│   ├── voice-cloning.md       # Voice cloning consent policy
│   └── voicestudio.md         # Voice Studio install, licensing & troubleshooting
├── scripts/                    # 25 Python scripts (mostly stdlib; audio tools use ffmpeg/faster-whisper)
│   ├── build_package.py       # Build lightweight browser-safe storyvoz.zip
│   ├── bundled_voices.py      # List bundled reference voices
│   ├── check.py               # Detect pronunciation, stutter, pause & pacing defects
│   ├── check_setup.py         # System & backend prerequisite checker
│   ├── clone_voice.py         # Create Voice Studio voice clone profile
│   ├── comparison_page.py     # Side-by-side HTML player for ElevenLabs candidates
│   ├── estimate_duration.py   # Estimate narration length from script & pace
│   ├── gemini.py              # Google Gemini TTS request builder & client
│   ├── generate_audio.py      # Single-pass audio generator (Gemini, ElevenLabs, Voice Studio)
│   ├── generate_captions.py   # .srt subtitle generator
│   ├── hard_words.py          # Find words the voice may mispronounce
│   ├── libra.py               # Libra-TTS downloader & local runner
│   ├── narrate.py             # Multi-take generation + verification orchestrator
│   ├── narrate_batch.py       # Resumable batch narration queue
│   ├── place_on_video.py      # Place each recorded line at its scene time in a video
│   ├── preferences.py         # Local preferences manager
│   ├── pronunciation.py       # Local pronunciation dictionary manager
│   ├── saved_phrases.py       # Manage saved sentence takes for reuse/swapping
│   ├── script.py              # Script reader/cleaner
│   ├── search_voices.py       # ElevenLabs voice library search
│   ├── sync.py                # Align subtitle chunks to audio duration
│   ├── transcriber.py         # faster-whisper wrapper
│   ├── versions_page.py       # Interactive HTML take selector (choose.html)
│   ├── voicestudio.py         # Local Voice Studio API client (port 3900)
│   └── volume.py              # ffmpeg -14 LUFS loudness normalization
├── tests/                      # unittest modules
├── voices/
│   ├── README.md               # Guide & licensing note for bundled voices
│   ├── voices.json             # Metadata for the 4 bundled voices
│   ├── *.wav                   # 4 Portuguese reference voice samples
│   └── libra/                  # Metadata & PT/EN preview clips for 8 Libra voices
├── INSTALL.md                  # Step-by-step installation guide
├── SKILL.md                    # Main Agent Skill instructions
├── LICENSE                     # MIT License (code only)
└── README.md
```

---

## Privacy, Consent & Safety

- **No files written inside the skill folder:** Drafts go to temp folders, finished audio goes where you choose, and local data (preferences, pronunciation dictionary, Libra model) lives in `~/.storyvoz/`.
- **Explicit voice cloning consent:** Cloning is only permitted for your own voice or with clear authorization from the voice owner.
- **No secret leaks:** Scripts read `GEMINI_API_KEY` and `ELEVENLABS_API_KEY` from environment variables; never paste API keys into a conversation.
- **Voice Studio gate:** Commands refuse to run without `--confirm` so the assistant cannot silently download or launch the 5–10 GB local app.
- **Gemini free tier disclosure:** Google uses free-tier inputs and outputs to improve its products. Avoid confidential content.

---

## Limitations

StoryVoz cannot hear audio the way a human does. Automated verification catches measurable defects (word mismatches, pauses over `0.45s` mid-sentence or `0.9s` overall, pacing outside `3.6–7.0` syllables/sec, low transcription confidence below `0.35`), but it cannot guarantee perfection or judge whether a delivery sounds natural. Pacing thresholds were tuned for Portuguese, so treat pacing warnings in other languages as hints. **Always listen to the final audio before publishing.**

---

## Testing & CI

Run the full unit test suite (Python 3.10+):

```bash
python -m unittest discover -s tests
```

GitHub Actions ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)) runs the suite on `ubuntu-latest` and `windows-latest` across Python `3.10` and `3.x`. On pushes to `main`, it automatically builds and publishes an updated lightweight `storyvoz.zip` to the [`navegador` release](https://github.com/gabriellcs7/StoryVoz/releases/tag/navegador).

---

## License

- **Source code:** [MIT License](LICENSE).
- **4 bundled reference voices (`voices/*.wav`):** Generated with OmniVoice (**CC-BY-NC**, non-commercial use only). They are not covered by the MIT license.
- **Libra-TTS voices & model:** [Apache 2.0](https://huggingface.co/Ekam/Libra-TTS) (allows commercial use).
- **Third-party services & models:** Voice Studio (`AGPL-3.0` app; individual models carry separate licenses), Google Gemini, and ElevenLabs are each governed by their own terms and licenses.

---

## Author

Created by **Gabriel Costa** ([@gabriellcs7](https://github.com/gabriellcs7)).
