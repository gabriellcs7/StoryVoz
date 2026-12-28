# StoryVoz

[![Testes](https://github.com/gabriellcs7/StoryVoz/actions/workflows/testes.yml/badge.svg)](https://github.com/gabriellcs7/StoryVoz/actions/workflows/testes.yml)

Skill para o Claude que cria a narração do seu vídeo (Reels, Shorts, TikTok, YouTube) com voz de IA, do roteiro ao áudio com legendas.

## O que ela faz

- **Roteiro:** adapta o texto para a fala, sugere três ganchos e estima a duração.
- **Vozes prontas:** já vem com duas vozes femininas e duas masculinas, [escolhidas de ouvido](vozes/LEIA-ME.md).
- **Escolha da voz:** recomenda vozes da ElevenLabs e monta uma página para ouvir lado a lado.
- **Narração conferida:** no Voice Studio, grava cada frase várias vezes, mede pronúncia, travamentos e ritmo, e fica com a melhor.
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

    git clone https://github.com/gabriellcs7/StoryVoz.git ~/.claude/skills/storyvoz

Depois, em uma conversa nova, peça ao Claude: "me ajude a fazer a narração do meu Reels".

Precisa de Python 3.10 ou mais novo. Alguns recursos pedem mais. Para ver o que falta no seu computador, peça ao Claude ou rode `python scripts/verificar.py` na pasta da skill:

| Para | Instale |
|---|---|
| Legendas sincronizadas e narração em MP3 | [ffmpeg](https://ffmpeg.org/download.html) |
| Narração conferida | ffmpeg, `pip install faster-whisper` e um modelo de cerca de 500 MB |
| Vozes da ElevenLabs | Uma [chave](https://elevenlabs.io/app/developers/api-keys) na variável de ambiente `ELEVENLABS_API_KEY` |
| Vozes sem assinatura e clonagem | [Voice Studio](https://github.com/debpalash/VoiceStudio) |

## ElevenLabs ou Voice Studio?

| | ElevenLabs | Voice Studio |
|---|---|---|
| Custo | Plano pago para usar a biblioteca pela API | Sem assinatura |
| Onde roda | Na internet | No seu computador |
| Espaço | Nenhum | De 5 a 10 GB |
| Uso comercial | Conforme o plano | Não, com o modelo padrão |

Como o Voice Studio ocupa espaço e demora mais, a skill sempre pergunta antes de usá-lo.

## Limites

A skill não ouve o áudio como uma pessoa. A conferência encontra defeitos que dá para medir, mas não garante uma narração perfeita nem julga se a voz soa natural. Ouça antes de publicar.

## Testes

    python -m unittest discover -s tests

## Licença

[MIT](LICENSE) para o código. As [vozes prontas](vozes/LEIA-ME.md) são só para uso não comercial, e os modelos de voz e os serviços usados têm as próprias licenças.
