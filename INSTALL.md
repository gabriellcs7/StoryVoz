# How to install StoryVoz

[Em português](INSTALAR.md)

The skill follows the open [Agent Skills](https://agentskills.io) standard, used by several AIs. What it can do depends on where you use it:

| | Program on your computer | Website or phone |
|---|---|---|
| Script, hooks and duration | Yes | Yes |
| Voice suggestions | Yes | Yes |
| Recording and checking the narration | Yes | No |
| Captions | Synced with the audio | With approximate times |

## On your computer

You need [Git](https://git-scm.com/downloads) and [Python](https://www.python.org/downloads/) 3.10 or newer. Choose the command for your program and paste it into the terminal (on Windows, use PowerShell).

**Codex, Antigravity, Gemini CLI, Cursor, GitHub Copilot, Windsurf (Devin Desktop) and OpenCode** read the same folder. One installation works for all of them:

```
git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.agents/skills/storyvoz"
```

**Claude Code** and the Code tab of the Claude app:

```
git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.claude/skills/storyvoz"
```

**Antigravity IDE**, if the skill doesn't appear with the first command:

```
git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.gemini/config/skills/storyvoz"
```

Then close and open the program and ask, in a new conversation: "help me make the voiceover for my Reel". If it doesn't use the skill, say "use the storyvoz skill".

Would you rather not use the terminal? Ask the AI itself: "install the skill https://github.com/gabriellcs7/StoryVoz in the .agents/skills/storyvoz folder of my user".

**Authorization requests:** some programs block the internet and folders outside the project. To record the narration, the skill may need your authorization.

### Update

Change the folder if you used another one:

```
git -C "$HOME/.agents/skills/storyvoz" pull
```

## In the browser

Download [storyvoz.zip](https://github.com/gabriellcs7/StoryVoz/releases/download/navegador/storyvoz.zip), the light version, without the voices. GitHub's "Download ZIP" doesn't work here: it includes audio files, which Gemini refuses.

| AI | Where to upload | Who can |
|---|---|---|
| [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) | Plugins → Skills → Add → Upload from your computer | Business, Enterprise, Healthcare and Edu plans |
| [Gemini](https://support.google.com/gemini?p=pn_skills) | Personalization → Skills → Create → Upload | People aged 18 or older |
| [Claude](https://support.claude.com/en/articles/12512180-using-skills-in-claude) | Plugins → Add → Upload plugin, with code execution turned on | All plans |

Button names may change. If Gemini doesn't accept the file, extract the zip and upload the `storyvoz` folder.

**ChatGPT on a personal plan, or another AI that accepts attachments:** attach `storyvoz.zip` to the conversation and write "follow the instructions in references/en/guide.md in this file". It only works in that conversation.

## If something goes wrong

- **The skill doesn't appear:** check that the file `storyvoz/SKILL.md` exists inside the `skills` folder, without an extra folder in between.
- **A program is missing:** ask the AI to run `python scripts/verificar.py`, which shows what is missing and how to fix it.
- **Messages in Portuguese:** run `python scripts/lingua.py en`.

Information from the official pages, checked on 2026-12-28: [Codex](https://developers.openai.com/codex/skills), [Antigravity](https://antigravity.google/docs/skills), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [Cursor](https://cursor.com/docs/context/skills), [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills), [Windsurf](https://docs.windsurf.com/windsurf/cascade/skills) and [OpenCode](https://opencode.ai/docs/skills/).
