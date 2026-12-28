# StoryVoz

[![Testes](https://github.com/gabriellcs7/StoryVoz/actions/workflows/testes.yml/badge.svg)](https://github.com/gabriellcs7/StoryVoz/actions/workflows/testes.yml)

Skill para ChatGPT (Codex), Claude, Gemini, Antigravity, Cursor, GitHub Copilot e outras IAs. Ela cria a narração do seu vídeo (Reels, Shorts, TikTok, YouTube) com voz de IA, do roteiro ao áudio com legendas.

<div align="center">
  <video src="https://github.com/user-attachments/assets/78809220-f7ec-4d74-bd6e-db629db8592e" width="70%" poster=""> </video>
</div>

## O que ela faz

- **Roteiro:** adapta o texto para a fala, sugere três ganchos e estima a duração.
- **Vozes prontas:** já vem com duas vozes femininas e duas masculinas, [escolhidas de ouvido](vozes/LEIA-ME.md).
- **Vozes grátis para uso comercial:** oito vozes da [Libra](references/libra.md), em português e inglês, sem chave e sem limite por dia.
- **Google Gemini:** vozes do Google pela internet, com uso gratuito limitado.
- **Escolha da voz:** recomenda vozes da ElevenLabs e monta uma página para ouvir lado a lado.
- **Narração conferida:** com a Libra ou o Voice Studio, grava cada frase várias vezes, mede pronúncia, travamentos e ritmo, e fica com a melhor.
- **Sua própria voz:** ensina a gravar e cria um perfil com ela, só com autorização de quem é dono da voz.
- **Escolher de ouvido:** uma página mostra as versões de cada frase, para você ficar com a preferida.
- **Refazer só uma frase:** troca o trecho que não ficou bom e mantém o resto.
- **Vários roteiros de uma vez:** narra uma série inteira em sequência e continua de onde parou.
- **Preferências:** lembra a sua voz e o seu estilo, só no seu computador e se você quiser.
- **Volume:** deixa a narração perto de -14 LUFS, a referência usada pelas redes.
- **Pronúncia:** guarda como falar nomes e siglas.
- **Legendas:** gera um `.srt` sincronizado com o áudio.

Funciona em português, inglês, espanhol, francês e italiano.

## Instalar

Escolha onde você usa a IA:

| Onde | Como |
|---|---|
| Codex, Antigravity, Gemini CLI, Cursor, GitHub Copilot, Windsurf ou OpenCode | `git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.agents/skills/storyvoz"` |
| Claude Code | `git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.claude/skills/storyvoz"` |
| ChatGPT, Gemini ou Claude no navegador | Envie o [storyvoz.zip](https://github.com/gabriellcs7/StoryVoz/releases/download/navegador/storyvoz.zip) na área de skills. Essa versão prepara o roteiro e as legendas, mas **não grava a narração** |

O [passo a passo](INSTALAR.md) mostra cada caso, como atualizar e quais planos aceitam skills.

Depois, em uma conversa nova, peça: "me ajude a fazer a narração do meu Reels".

Precisa de Python 3.10 ou mais novo. Alguns recursos pedem mais. Para ver o que falta no seu computador, peça à IA ou rode `python scripts/verificar.py` na pasta da skill:

| Para | Instale |
|---|---|
| Legendas sincronizadas e narração em MP3 | [ffmpeg](https://ffmpeg.org/download.html) |
| Narração conferida | ffmpeg, `pip install faster-whisper` e um modelo de cerca de 500 MB |
| Vozes da Libra | ffmpeg, `faster-whisper` e o modelo de 1,7 GB, que a skill baixa com o seu aval |
| Vozes do Gemini | ffmpeg e uma [chave do Google](https://aistudio.google.com/apikey) na variável de ambiente `GEMINI_API_KEY` |
| Vozes da ElevenLabs | Uma [chave](https://elevenlabs.io/app/developers/api-keys) na variável de ambiente `ELEVENLABS_API_KEY` |
| Vozes padrão e clonagem | [Voice Studio](https://github.com/debpalash/VoiceStudio) |

## Qual voz escolher?

| | Libra | Google Gemini | Voice Studio | ElevenLabs |
|---|---|---|---|---|
| Custo | Grátis | Grátis, com limite por dia | Grátis | Plano pago para usar a biblioteca pela API |
| Chave | Não precisa | Precisa | Não precisa | Precisa |
| Onde roda | No seu computador | Na internet | No seu computador | Na internet |
| Espaço | 1,7 GB | Nenhum | De 5 a 10 GB | Nenhum |
| Clonar a própria voz | Não | Não, por esta skill | Sim | Não, por esta skill |
| Uso comercial | Sim, pela licença Apache 2.0 | Confira os [termos](https://ai.google.dev/gemini-api/terms) | Não, com o modelo padrão | Conforme o plano |

No uso gratuito do Gemini, o Google usa os textos e os áudios para melhorar os produtos dele.

Como o Voice Studio ocupa espaço e demora mais, a skill sempre pergunta antes de usá-lo.

## Limites

A skill não ouve o áudio como uma pessoa. A conferência encontra defeitos que dá para medir, mas não garante uma narração perfeita nem julga se a voz soa natural. Ouça antes de publicar.

## Testes

    python -m unittest discover -s tests

## Licença

[MIT](LICENSE) para o código. As [quatro vozes prontas](vozes/LEIA-ME.md) são só para uso não comercial. A Libra tem licença Apache 2.0. Os modelos de voz e os serviços usados têm as próprias licenças.
