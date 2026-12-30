# StoryVoz

[![Tests](https://github.com/gabriellcs7/StoryVoz/actions/workflows/testes.yml/badge.svg)](https://github.com/gabriellcs7/StoryVoz/actions/workflows/testes.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Standard](https://img.shields.io/badge/Standard-Agent%20Skills-181717)
![License](https://img.shields.io/badge/License-MIT-yellow)

StoryVoz is an [Agent Skill](https://agentskills.io) that guides AI assistants through creating video voiceovers — from script adaptation and voice selection to verified AI narration and `.srt` subtitles — for Reels, Shorts, TikTok, YouTube, and other video formats.

It works with **ChatGPT (Codex)**, **Claude (Code & Web)**, **Gemini (CLI & Web)**, **Antigravity**, **Cursor**, **GitHub Copilot**, **Windsurf (Devin Desktop)**, **OpenCode**, and other assistants that support Agent Skills.

Supported narration languages: **Portuguese**, **English**, **Spanish**, **French**, and **Italian**.

> **Language note:** Write to StoryVoz in English and it follows the [English guides](references/en/guide.md) and replies in English. To see the script messages in English too, run `python scripts/lingua.py en` once. File names and CLI flags stay in Portuguese, and the narration keeps the language of your script.

<div align="center">
  <video src="https://github.com/user-attachments/assets/78809220-f7ec-4d74-bd6e-db629db8592e" width="70%" poster=""> </video>
</div>

---

## What It Does

- **Script adaptation & hooks:** Rewrites text for natural speech, suggests three opening hooks, and estimates spoken duration against your target length (`lento`, `normal`, or `rapido` pacing).
- **Bundled sample voices:** Ships with 4 Portuguese reference voices (2 female, 2 male) [picked by ear](vozes/LEIA-ME.md) for non-commercial use through Voice Studio.
- **Commercial-safe local voices (Libra):** Includes 8 voices (4 female, 4 male) from [Libra-TTS](references/libra.md) that run locally with no API key, no daily cap, and an Apache 2.0 license. Samples in Portuguese and English are included in [`vozes/libra/`](vozes/libra).
- **Google Gemini voices:** Supports cloud TTS via Google's Gemini API, with a limited free tier and tone/pacing instructions.
- **ElevenLabs voice discovery:** Searches ElevenLabs voices by language, accent, and gender, and generates a side-by-side HTML comparison page (`vozes.html`) to listen before spending credits.
- **Quality-checked narration:** With Libra or Voice Studio, generates multiple takes per sentence (3 by default, up to 6 if none pass), transcribes them with `faster-whisper`, checks for pronunciation mismatches, mid-sentence stutters, long pauses, unclear words, questions that sound like statements, and pacing issues, then stitches the best takes together.
- **Voiceover for a finished video:** Reads scene times such as `[0:03]` from the script, records one line per scene, warns when a line doesn't fit, lowers the original sound while the voice speaks, and saves a new video without re-encoding the picture (`colocar_no_video.py`). It doesn't cut footage or add music.
- **Pick by ear:** Generates an interactive `escolher.html` page inside the `narracao-frases` folder so you can audition every take of each sentence and swap favorites without regenerating audio.
- **Single-sentence retakes:** Re-records only specific sentences (`--refazer`) or any line whose text or pronunciation changed (`--aproveitar`), preserving the rest of the narration.
- **Your own voice (with consent):** Walks you through recording a 10–20 second sample, creates a local Voice Studio profile only after explicit authorization, and narrates with it.
- **Batch series narration:** Processes a folder of `.txt` scripts sequentially (`narrar_varios.py`), estimates remaining time, skips failures without stopping the queue, and resumes from where it left off if interrupted.
- **Loudness normalization:** Levels final audio near **-14 LUFS** (the common social media target) using `ffmpeg` with peak limiting.
- **Pronunciation dictionary:** Stores custom spoken forms for names, acronyms, and loanwords in `~/.storyvoz/pronuncia.json` while keeping the script and subtitles spelled correctly.
- **Local preferences:** Optionally remembers your preferred voice, tone, platform, duration, language, and commercial flag in `~/.storyvoz/preferencias.json` — strictly on your computer.
- **Subtitles:** Generates `.srt` caption files synced to the final audio via `ffmpeg` (or estimated from a target duration when no audio file is available).

---

## How the Workflow Works

When triggered (for example: *"help me make a voiceover for my Reel"*), the assistant follows six steps defined in [`SKILL.md`](SKILL.md):

1. **Understand the video** — Loads saved preferences (if any) and asks only what's missing: script/topic, platform & duration, audience & tone, language & voice preference, and whether the video is commercial.
2. **Prepare the script** — Adapts the copy for speech, estimates duration against the target, proposes three hook options, and asks for approval before generating any audio.
3. **Choose a voice** — Lists bundled and Libra voices with audio previews, presents eligible options (filtering out non-commercial tools for commercial videos), and waits for your choice.
4. **Confirm Voice Studio (when selected)** — Always asks for explicit confirmation before installing, opening, cloning, or generating with Voice Studio, explaining its 5–10 GB footprint and generation time.
5. **Generate & verify** — Runs `verificar.py` to confirm prerequisites, then generates multi-take narration with Libra or Voice Studio (or single-take narration with Gemini/ElevenLabs).
6. **Deliver & refine** — Reports any sentences flagged `CHECK` (`CONFERIR`), points you to `escolher.html` to audition takes, handles targeted retakes or pronunciation fixes, creates `.srt` subtitles if requested, and offers to save preferences.

See the worked examples (in Portuguese): a [café Reel script](exemplos/reels-cafeteria.md), a [finished video narrated with Libra](exemplos/video-cafeteria-libra.md), a [Short with Google Gemini](exemplos/curiosidade-gemini.md), and [your own voice](exemplos/voz-propria.md).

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

All 8 voices speak Portuguese, English, Spanish, French, and Italian. Preview clips in Portuguese and English are in [`vozes/libra/`](vozes/libra).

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

Generated with OmniVoice (`CC-BY-NC`) — no real person's recording was used. Full details in [`vozes/LEIA-ME.md`](vozes/LEIA-ME.md).

| Voice ID | Best for | Sample |
|---|---|---|
| `feminina-jovem` | Light, approachable tone | [feminina-jovem.wav](vozes/feminina-jovem.wav) |
| `feminina-aguda` | Bright, energetic tone | [feminina-aguda.wav](vozes/feminina-aguda.wav) |
| `masculina-jovem` | Casual, conversational | [masculina-jovem.wav](vozes/masculina-jovem.wav) |
| `masculina-adulta` | Serious, explanatory tone | [masculina-adulta.wav](vozes/masculina-adulta.wav) |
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

Download the lightweight **[storyvoz.zip](https://github.com/gabriellcs7/StoryVoz/releases/download/navegador/storyvoz.zip)** package from Releases. It excludes audio files (which Gemini rejects) and contains only the guides (in both languages) and the scripts that work offline (script timing and subtitles).

- **ChatGPT:** Plugins → Skills → Add → Upload from your computer *(Business, Enterprise, Healthcare, and Edu plans)*. On personal plans, attach `storyvoz.zip` to the chat and ask it to follow `references/en/guide.md`.
- **Gemini:** Customize → Skills → Create → Upload *(18+)*. If the zip isn't accepted, extract it and upload the `storyvoz` folder.
- **Claude:** Plugins → Add → Upload plugin *(with code execution enabled, available on all plans)*.

See [`INSTALL.md`](INSTALL.md) ([Portuguese version](INSTALAR.md)) for full per-tool instructions and troubleshooting.

---

## Requirements & Environment Check

Run the built-in diagnostic script from the skill folder to see what's ready and what's missing:

```bash
python scripts/verificar.py
# Or check a specific backend:
python scripts/verificar.py --para libra
python scripts/verificar.py --para gemini
python scripts/verificar.py --para voicestudio
python scripts/verificar.py --para elevenlabs
```

| Goal | What to install / configure |
|---|---|
| Script timing & approximate `.srt` subtitles | Python 3.10+ (standard library only) |
| Synced `.srt` subtitles, MP3 output & loudness leveling | [ffmpeg](https://ffmpeg.org/download.html) (includes `ffprobe`) |
| Quality-checked narration | `ffmpeg`, `pip install faster-whisper`, and a ~500 MB transcription model |
| Libra local voices | `ffmpeg`, `faster-whisper`, and the 1.7 GB Libra model (`python scripts/libra.py baixar`, downloaded only after confirmation) |
| Google Gemini voices | `ffmpeg` and a [Google AI Studio API key](https://aistudio.google.com/apikey) in the `GEMINI_API_KEY` environment variable |
| ElevenLabs voices | An [ElevenLabs API key](https://elevenlabs.io/app/developers/api-keys) in the `ELEVENLABS_API_KEY` environment variable |
| Bundled voices & voice cloning | [Voice Studio](https://github.com/debpalash/VoiceStudio) running locally on port `3900` |

> **Never paste API keys into the chat.** Set `GEMINI_API_KEY` or `ELEVENLABS_API_KEY` as environment variables on your system and restart your AI client.

---

## Quick Script Reference

Run commands from the StoryVoz folder (use `python3` if `python` isn't available). Use full paths for files stored outside the skill directory. Narration defaults to Portuguese (`--idioma pt`), so set `--idioma` to the language of your script.

```bash
# Show script messages in English (saved for next time; use "pt" to switch back)
python scripts/lingua.py en

# Estimate script duration (pacing: lento=130 wpm, normal=150 wpm, rapido=170 wpm)
python scripts/estimar_duracao.py script.txt --ritmo normal --meta 30

# List bundled reference voices and Libra voices
python scripts/vozes_prontas.py
python scripts/libra.py

# Download Libra model (1.7 GB, resumable, stored in ~/.storyvoz/libra)
python scripts/libra.py baixar

# Narrate and verify with Libra (no API key, no --confirmar needed)
python scripts/narrar_conferido.py script.txt --libra omar --idioma en --saida narration.mp3

# Narrate and verify with Voice Studio (--confirmar required after user consent)
python scripts/narrar_conferido.py script.txt --confirmar --padrao feminina-jovem --idioma en --saida narration.mp3

# Swap specific sentence takes after listening to narration-frases/escolher.html
python scripts/narrar_conferido.py script.txt --aproveitar narration.mp3 --escolher 2:3 5:1 --saida narration-2.mp3

# Re-record only specific sentences (or changed lines)
python scripts/narrar_conferido.py script.txt --confirmar --aproveitar narration.mp3 --refazer 3 5 --saida narration-2.mp3

# Narrate with Google Gemini (single take to preserve daily quota)
python scripts/gerar_audio.py script.txt --ferramenta gemini --voz Puck --estilo "warm and cheerful" --confirmar --saida narration.mp3

# Search ElevenLabs voices and build a comparison HTML page
python scripts/buscar_vozes.py --idioma pt --genero female --saida voices.json
python scripts/pagina_comparativa.py voices.json --saida voices.html

# Narrate with ElevenLabs (spends credits; omit --confirmar first to preview text length)
python scripts/gerar_audio.py script.txt --voz VOICE_ID --confirmar --saida narration.mp3

# Check an existing audio file without regenerating anything
python scripts/narrar_conferido.py script.txt --idioma en --so-conferir narration.mp3

# Normalize volume to -14 LUFS
python scripts/volume.py narration.mp3 --saida narration-leveled.mp3

# Put a narration on a finished video (script lines start with a time, like "[0:03] Hello.")
python scripts/colocar_no_video.py video.mp4 script.txt narration.mp3 --saida video-narrated.mp4 --legendas captions.srt

# Generate .srt subtitles (synced to audio, or estimated with --duracao)
python scripts/gerar_legendas.py script.txt --audio narration.mp3 --saida captions.srt
python scripts/gerar_legendas.py script.txt --duracao 30 --saida captions.srt

# Clone your own voice in Voice Studio (requires explicit consent)
python scripts/clonar_voz.py "recording.wav" --nome "My Voice" --idioma en --autorizado --confirmar

# Narrate a batch folder of .txt scripts sequentially (Libra or Voice Studio)
python scripts/narrar_varios.py scripts_folder --pasta narrations --libra omar --idioma en

# Manage pronunciation dictionary (~/.storyvoz/pronuncia.json)
python scripts/pronuncia.py adicionar "Story Voz" "Stóri Vóz"
python scripts/pronuncia.py listar
python scripts/pronuncia.py remover "Story Voz"

# Manage local preferences (~/.storyvoz/preferencias.json)
python scripts/preferencias.py mostrar
python scripts/preferencias.py guardar voz=omar plataforma=Reels duracao=30
python scripts/preferencias.py esquecer tom
```

---

## Repository Structure

```text
StoryVoz/
├── .github/workflows/
│   └── testes.yml              # CI matrix (Ubuntu & Windows, Python 3.10 & 3.x) + browser zip release
├── exemplos/
│   ├── curiosidade-gemini.md   # Worked example: Short narrated with Google Gemini
│   ├── reels-cafeteria.md      # Worked example: commercial coffee shop Reel
│   ├── video-cafeteria-libra.md # Worked example: finished video narrated with Libra
│   └── voz-propria.md          # Worked example: cloning your own voice
├── references/                 # 17 focused guides read on demand by the AI assistant
│   ├── en/                     # English version of every guide (start at guide.md)
│   ├── clonagem.md             # Voice cloning consent policy
│   ├── clonar-minha-voz.md     # Recording & cloning workflow
│   ├── conferencia.md          # Verification, picking takes & retakes
│   ├── elevenlabs.md           # Searching, comparing & generating with ElevenLabs
│   ├── ganchos.md              # Opening hook patterns
│   ├── gemini.md               # Google Gemini setup, limits & voices
│   ├── libra.md                # Libra-TTS setup, voices & caveats
│   ├── navegador.md            # Browser / mobile fallback workflow
│   ├── outras-vozes.md         # Describing custom voices in Voice Studio
│   ├── plataformas.md          # Tone & pacing by platform
│   ├── preferencias.md         # Local preference persistence rules
│   ├── pronuncia.md            # Custom pronunciation dictionary guide
│   ├── recomendacao.md         # How to present voice recommendations
│   ├── roteiro.md              # Writing & adapting scripts for speech
│   ├── varios-roteiros.md      # Batch narration workflow
│   ├── video-pronto.md         # Adding a voiceover to a finished video
│   └── voicestudio.md          # Voice Studio install, licensing & troubleshooting
├── scripts/                    # 25 Python scripts (mostly stdlib; audio tools use ffmpeg/faster-whisper)
│   ├── buscar_vozes.py         # ElevenLabs voice library search
│   ├── clonar_voz.py           # Create Voice Studio voice clone profile
│   ├── colocar_no_video.py     # Place each recorded line at its scene time in a video
│   ├── conferir.py             # Detect pronunciation, stutter, pause & pacing defects
│   ├── empacotar.py            # Build lightweight browser-safe storyvoz.zip
│   ├── en.json                 # English version of the script messages
│   ├── estimar_duracao.py      # Estimate narration length from script & pace
│   ├── frases_guardadas.py     # Manage saved sentence takes for reuse/swapping
│   ├── gemini.py               # Google Gemini TTS request builder & client
│   ├── gerar_audio.py          # Single-pass audio generator (Gemini, ElevenLabs, Voice Studio)
│   ├── gerar_legendas.py       # .srt subtitle generator
│   ├── libra.py                # Libra-TTS downloader & local runner
│   ├── lingua.py               # Choose the language of the script messages
│   ├── narrar_conferido.py     # Multi-take generation + verification orchestrator
│   ├── narrar_varios.py        # Resumable batch narration queue
│   ├── pagina_comparativa.py   # Side-by-side HTML player for ElevenLabs candidates
│   ├── pagina_versoes.py       # Interactive HTML take selector (escolher.html)
│   ├── preferencias.py         # Local preferences manager
│   ├── pronuncia.py            # Local pronunciation dictionary manager
│   ├── roteiro.py              # Script reader/cleaner
│   ├── sincronizar.py          # Align subtitle chunks to audio duration
│   ├── transcritor.py          # faster-whisper wrapper
│   ├── verificar.py            # System & backend prerequisite checker
│   ├── voicestudio.py          # Local Voice Studio API client (port 3900)
│   ├── volume.py               # ffmpeg -14 LUFS loudness normalization
│   └── vozes_prontas.py        # List bundled reference voices
├── tests/                      # unittest modules
├── vozes/
│   ├── LEIA-ME.md              # Guide & licensing note for bundled voices
│   ├── vozes.json              # Metadata for the 4 bundled voices
│   ├── *.wav                   # 4 Portuguese reference voice samples
│   └── libra/                  # Metadata & PT/EN preview clips for 8 Libra voices
├── INSTALAR.md                 # Step-by-step installation guide (Portuguese)
├── INSTALL.md                  # Step-by-step installation guide (English)
├── SKILL.md                    # Main Agent Skill instructions
├── LICENSE                     # MIT License (code only)
└── README.md
```

---

## Privacy, Consent & Safety

- **No files written inside the skill folder:** Drafts go to temp folders, finished audio goes where you choose, and local data (preferences, pronunciation dictionary, Libra model) lives in `~/.storyvoz/`.
- **Explicit voice cloning consent:** Cloning is only permitted for your own voice or with clear authorization from the voice owner.
- **No secret leaks:** Scripts read `GEMINI_API_KEY` and `ELEVENLABS_API_KEY` from environment variables; never paste API keys into a conversation.
- **Voice Studio gate:** Commands refuse to run without `--confirmar` so the assistant cannot silently download or launch the 5–10 GB local app.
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

GitHub Actions ([`.github/workflows/testes.yml`](.github/workflows/testes.yml)) runs the suite on `ubuntu-latest` and `windows-latest` across Python `3.10` and `3.x`. On pushes to `main`, it automatically builds and publishes an updated lightweight `storyvoz.zip` to the [`navegador` release](https://github.com/gabriellcs7/StoryVoz/releases/tag/navegador).

---

## License

- **Source code:** [MIT License](LICENSE).
- **4 bundled reference voices (`vozes/*.wav`):** Generated with OmniVoice (**CC-BY-NC**, non-commercial use only). They are not covered by the MIT license.
- **Libra-TTS voices & model:** [Apache 2.0](https://huggingface.co/Ekam/Libra-TTS) (allows commercial use).
- **Third-party services & models:** Voice Studio (`AGPL-3.0` app; individual models carry separate licenses), Google Gemini, and ElevenLabs are each governed by their own terms and licenses.

---

## Author

Created by **Gabriel Costa** ([@gabriellcs7](https://github.com/gabriellcs7)).
