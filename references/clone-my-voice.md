# Cloning your own voice in Voice Studio

The question in step 4 of [SKILL.md](../SKILL.md) comes first. Then follow [voice-cloning.md](voice-cloning.md): confirm that the voice belongs to the person or that its owner gave authorization. Explain that the default model is **non-commercial**, even with their own voice.

## 1. Teach how to record

- On Windows, open **Sound Recorder**. On a phone, use the recorder and send the file to the computer.
- A quiet place, no music, microphone a hand's width from the mouth.
- Speak in the same tone they want in the videos, for 10 to 20 seconds.

Ask the person to read exactly this text:

> Hi, this is my real voice. I like to speak calmly and clearly. Today I have some news: I wrote a short script for my video. Notice the rhythm, take a deep breath, and let's record. It's great to have you here until the end!

Ask for the path of the recorded file.

## 2. Create the profile

With Voice Studio open:

    python scripts/clonar_voz.py "RECORDING_PATH" --nome "My Voice" --idioma en --autorizado --confirmar

Only use `--autorizado` after the person confirms. If they said a different text, put exactly what was said in `--texto`. For another language, translate the text above, have the person read it, and put it in `--texto`. For Portuguese, `--texto` isn't needed if they read this one:

> Oi, esta é a minha voz de verdade. Gosto de falar com calma e clareza. Hoje quero contar uma novidade: preparei um roteiro curto para o meu vídeo. Repare no ritmo, respire fundo e vamos gravar. Que bom ter você aqui até o final!

**If the script fails**, teach them to do it in the program: create a voice profile, upload the recording, enter the spoken text, choose the language and save it as `My Voice`.

## 3. Generate with the cloned voice

    python scripts/narrar_conferido.py roteiro.txt --confirmar --voz "My Voice" --idioma en --saida narracao.mp3

Ask the person to listen. If it doesn't sound like them, record again in a quieter place and create another profile.

For the next videos the profile already exists: go straight to this step.

The recording and the audio files stay on the person's computer. Don't put them in repositories.
