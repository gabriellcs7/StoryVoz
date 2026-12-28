# No navegador ou no celular

Aqui você não alcança o computador da pessoa, então **não consegue gravar a narração**. Diga isso logo no começo e nunca dê a entender que um áudio foi gerado. O que dá para entregar: roteiro, ganchos, duração, indicação de voz e legendas.

## Roteiro

Faça os passos 1 e 2 do `SKILL.md`, sem consultar preferências. Se puder rodar código, `estimar_duracao.py` e `gerar_legendas.py` funcionam sem internet. Se não puder, divida o número de palavras por 2,5 (ritmo normal) para achar os segundos, e avise que é uma conta aproximada.

## Voz

Ofereça os caminhos e indique o que combina com o vídeo:

1. **Instalar a StoryVoz no computador:** libera as vozes gratuitas da Libra, a conferência e as legendas sincronizadas. O passo a passo está em https://github.com/gabriellcs7/StoryVoz/blob/main/INSTALAR.md
2. **Google AI Studio:** a pessoa cola o roteiro em https://aistudio.google.com/generate-speech e baixa o áudio. Indique uma voz de [gemini.md](gemini.md) e uma instrução de tom em inglês. Conte antes o que esse guia diz sobre uso dos textos e uso comercial.
3. **Site da ElevenLabs:** a pessoa busca em https://elevenlabs.io/app/voice-library. Passe os filtros a usar e os avisos de [recomendacao.md](recomendacao.md). Não invente nomes de vozes.
4. **Gravar com a própria voz,** sem IA.

Entregue o texto da narração em um bloco separado, pronto para copiar, só com o que deve ser falado.

## Legendas

Com o áudio pronto, pergunte quantos segundos ele tem:

    python scripts/gerar_legendas.py roteiro.txt --duracao 30 --saida legendas.srt

Os tempos são aproximados: peça para conferir no editor de vídeo.
