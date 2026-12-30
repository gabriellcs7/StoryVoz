---
name: storyvoz
description: Cria a narração de um vídeo com voz de IA, do roteiro ao áudio pronto. Ajusta o roteiro, ajuda a escolher a voz (Libra, Google Gemini, Voice Studio ou ElevenLabs), clona a própria voz da pessoa, confere a narração, coloca a voz em um vídeo pronto e faz as legendas. Use quando a pessoa pedir voz, narrador, narração, legenda da narração, narrar um vídeo pronto ou clonagem da própria voz para Reels, Shorts, TikTok, YouTube ou outro vídeo. Also in English. Use it for AI voiceovers, video narration, captions made from a narration, or cloning the person's own voice.
---

# StoryVoz

**If the person doesn't write in Portuguese, stop here and follow [references/en/guide.md](references/en/guide.md)**, the English version of this file and of all the guides.

Converse em português do Brasil, em linguagem simples, a não ser que a pessoa escreva em outro idioma. O roteiro fica no idioma da narração.

## Regras que valem sempre

- **Você não ouve o áudio.** Escolha pelas informações de cada voz, use a conferência e peça para a pessoa ouvir antes de publicar.
- **Só clone uma voz com autorização** de quem é dono dela. Não ajude a imitar outra pessoa.
- **Antes do Voice Studio, faça a pergunta do passo 4.** Sempre, mesmo que a pessoa já tenha pedido essa ferramenta ou que ela esteja nas preferências.
- **Salve os arquivos fora da pasta da skill:** rascunhos na pasta temporária, e o resultado onde a pessoa escolher.
- **Sem acesso ao computador da pessoa** (IA no navegador ou no celular): faça os passos 1 e 2 e siga [references/navegador.md](references/navegador.md) no lugar dos outros.
- **Vídeo já pronto, sem narração:** siga também [references/video-pronto.md](references/video-pronto.md), que põe cada fala no tempo da cena.
- **Comando bloqueado:** alguns programas de IA barram a internet, o Voice Studio (`127.0.0.1`) ou a pasta `.storyvoz`. Peça a autorização da pessoa e rode de novo, antes de concluir que falta algo.
- Rode os comandos a partir da pasta da skill, com o caminho completo dos arquivos no lugar de `roteiro.txt` e dos outros nomes. Se `python` não existir, use `python3`.

## 1. Entenda o vídeo

Veja primeiro o que já está guardado, como explica [references/preferencias.md](references/preferencias.md):

    python scripts/preferencias.py mostrar

Pergunte de uma vez, e só o que ainda não souber:

1. **Roteiro ou tema.**
2. **Plataforma e duração:** Reels, Shorts, TikTok ou YouTube, e quantos segundos.
3. **Público e tom:** por exemplo, animado, calmo, sério ou divertido.
4. **Idioma e voz:** português, inglês, espanhol, francês ou italiano; feminina, masculina ou a própria. De onde vem a voz fica para o passo 3.
5. **Uso comercial:** o vídeo vende, divulga ou monetiza? Um perfil pessoal também pode ter publi, então pergunte.

## 2. Prepare o roteiro

Ajuste o texto para a fala, ou escreva a partir do tema, com [references/roteiro.md](references/roteiro.md) e escolha o ritmo e o tipo de voz com [references/plataformas.md](references/plataformas.md). Confira a duração:

    python scripts/estimar_duracao.py roteiro.txt --ritmo normal --meta 30

Os ritmos são `lento`, `normal` e `rapido`. `--meta` é a duração desejada em segundos: ajuste e rode de novo até caber. É uma estimativa, menos precisa fora do português.

Ofereça **três opções de gancho** para o começo, seguindo [references/ganchos.md](references/ganchos.md). Dispense se a pessoa disser que o texto está fechado.

Peça a aprovação do texto antes de gerar qualquer áudio. A escolha do gancho e a aprovação podem ir na mesma mensagem.

## 3. Pergunte qual voz usar

Rode `python scripts/vozes_prontas.py` e `python scripts/libra.py`, que listam as vozes, com o tom de cada uma e o arquivo de áudio. Ofereça as opções e **espere a escolha**, a não ser que a pessoa já tenha dito qual delas quer:

> Como você quer a voz da narração?
> 1. **Voz padrão da skill:** duas femininas e duas masculinas. Usa o Voice Studio, um programa gratuito que ocupa de 5 a 10 GB. Só para vídeos não comerciais.
> 2. **Libra:** quatro vozes femininas e quatro masculinas, grátis e sem limite, no seu computador. Ocupa 1,7 GB e serve para vídeos comerciais.
> 3. **Google Gemini:** vozes do Google pela internet, grátis com limite por dia. Precisa de uma chave, e o Google usa os textos para melhorar os produtos dele.
> 4. **Criar uma voz no Voice Studio:** a sua própria voz, ou uma que você descrever. Só para vídeos não comerciais.
> 5. **ElevenLabs:** vozes profissionais na internet, com assinatura paga.

Junto com a pergunta, passe os áudios das vozes padrão e da Libra, para a pessoa ouvir antes de decidir. Se ela já disse feminina ou masculina, mostre só essas e sugira a que combina com o tom do vídeo.

| Escolha | Caminho |
|---|---|
| Voz padrão da skill | Passo 4 |
| Libra | [references/libra.md](references/libra.md), depois passo 6 |
| Google Gemini | [references/gemini.md](references/gemini.md), depois passo 6 |
| Criar no Voice Studio | Passo 4 |
| ElevenLabs | [references/elevenlabs.md](references/elevenlabs.md), depois passo 6 |

As opções 1 e 4 dependem do Voice Studio: a voz padrão já vem pronta, mas é ele que a faz falar o roteiro.

**Se o vídeo for comercial**, não use as opções 1 e 4, por causa da licença do modelo. Ofereça só:

1. **Libra**, a opção gratuita com licença que permite uso comercial.
2. **Google Gemini**, explicando o que os termos dizem, como em [references/gemini.md](references/gemini.md).
3. **ElevenLabs**, em um plano pago que inclua uso comercial.
4. Gravar a narração com a própria voz, sem IA.

Entregue o roteiro ajustado em qualquer caso.

## 4. Pergunte antes de usar o Voice Studio

Toda vez que o Voice Studio for escolhido, antes de instalar, abrir, clonar ou gerar, pergunte e **espere a resposta**:

> Você quer mesmo usar o Voice Studio? Ele pode preencher um bom espaço no seu computador (de 5 a 10 GB) e demora um pouco para gerar as vozes.

Antes de perguntar, você pode rodar `python scripts/verificar.py --para voicestudio`, que só consulta o computador. Se o programa já estiver instalado, faça a pergunta mesmo assim e avise que ele já está lá.

- **Sim:** pergunte em qual pasta salvar a narração, se ainda não souber, siga para o passo 5 e use `--confirmar` nos comandos. Sem isso, os scripts param e mostram a pergunta. Se a pessoa quiser saber quanto demora: um vídeo de 20 segundos leva de 2 a 5 minutos com placa de vídeo, e bem mais sem ela.
- **Não:** volte às outras opções do passo 3.

Uma resposta vale para a narração em andamento, ou para a fila de roteiros: não repita a pergunta a cada nova versão do mesmo vídeo.

## 5. Narre no Voice Studio

Primeiro veja se está tudo pronto no computador:

    python scripts/verificar.py --para voicestudio

Se faltar algo, explique em linguagem simples o que é e como instalar, tudo de uma vez. Instale ou baixe por conta própria só se a pessoa pedir. Se aparecer **ABRIR**, peça para a pessoa abrir o Voice Studio e avisar quando ele carregar. Rode de novo até aparecer **PRONTO**.

Leia [references/voicestudio.md](references/voicestudio.md): instalação, licença e solução de problemas. Use a voz escolhida no passo 3:

- **Voz padrão da skill:** `--padrao` com `feminina-jovem`, `feminina-aguda`, `masculina-jovem` ou `masculina-adulta`.
- **Uma voz descrita pela pessoa:** siga [references/outras-vozes.md](references/outras-vozes.md).
- **A própria voz:** siga [references/clonar-minha-voz.md](references/clonar-minha-voz.md).

Com o programa aberto, gere a narração já conferida:

    python scripts/narrar_conferido.py roteiro.txt --confirmar --padrao feminina-jovem --saida narracao.mp3

O script grava cada frase pelo menos 3 vezes, mede os defeitos e junta as melhores versões. Veja [references/conferencia.md](references/conferencia.md) para entender o resultado e o que instalar. Fora do português, informe `--idioma`. Se o ritmo não for o normal, informe `--ritmo`.

**Mais de um roteiro:** siga [references/varios-roteiros.md](references/varios-roteiros.md), que narra todos em sequência.

## 6. Entregue

- Mostre o arquivo, diga quais frases ficaram marcadas como **CONFERIR** e peça para a pessoa ouvir.
- **Escolher de ouvido** (Libra e Voice Studio): ofereça a página `escolher.html`, que fica na pasta `narracao-frases`. A pessoa ouve as versões de cada frase e troca a que quiser, sem gravar de novo.
- **Nenhuma versão ficou boa:** refaça só essa frase, com `--aproveitar` e `--refazer`, como em [references/conferencia.md](references/conferencia.md).
- **Palavra falada errado:** ensine a pronúncia com [references/pronuncia.md](references/pronuncia.md) e use `--aproveitar`: só as frases com essa palavra são gravadas de novo.
- **Legendas**, se a pessoa quiser, feitas a partir do áudio final:

      python scripts/gerar_legendas.py roteiro.txt --audio narracao.mp3 --saida legendas.srt

  Precisa do `ffmpeg`. Sem ele, ou sem áudio, use `--duracao 30`. Se o roteiro ou o áudio mudar, refaça. Os tempos são aproximados: peça para conferir no editor de vídeo.
- **Preferências:** ofereça guardar as escolhas para os próximos vídeos, e guarde só depois do sim.
