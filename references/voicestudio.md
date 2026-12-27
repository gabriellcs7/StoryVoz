# Voice Studio: a opção sem assinatura

[Voice Studio](https://github.com/debpalash/VoiceStudio) é um programa de terceiros, de código aberto, que gera e clona vozes no próprio computador, sem precisar de conta. O modelo padrão fala os cinco idiomas da skill.

Informações consultadas em 26/12/2026; confira se ainda valem.

## Antes de tudo

1. **Faça a pergunta do passo 4 do [SKILL.md](../SKILL.md)** e espere a resposta. O programa com os modelos ocupou cerca de 8 GB em um computador com Windows.
2. **Avise sobre a licença**, abaixo.

## Licença

A licença do programa (AGPL-3.0) **não vale para os modelos de voz**. Cada modelo tem a sua.

- O modelo padrão, OmniVoice, é **não comercial** (CC-BY-NC). Não serve para anúncio, divulgação de negócio ou vídeo monetizado, nem com a própria voz da pessoa.
- Para uso comercial, a pessoa precisa conferir a licença do modelo no Model Manager do programa. O [inventário do projeto](https://github.com/debpalash/VoiceStudio/blob/main/docs/licensing/model-inventory.md) não marcava nenhum como liberado.

## Instalação

A pessoa instala por conta própria, pela [página de versões](https://github.com/debpalash/VoiceStudio/releases). Não execute instaladores por ela sem um pedido claro.

- No Windows, o instalador **não é assinado**, e o sistema mostra um alerta de segurança. Explique isso antes.
- Na primeira vez, o programa baixa os modelos de voz pela internet.
- Com placa de vídeo é bem mais rápido. Também funciona só com o processador.

Os scripts conversam com o programa aberto, no próprio computador (porta 3900).

## Vozes padrão

Vêm com a skill, na pasta [vozes](../vozes/LEIA-ME.md), e foram as preferidas em um teste de escuta em português, com uma pessoa. `narrar_conferido.py` usa o áudio delas como referência em todas as frases, para o timbre não mudar no meio da narração.

Falam português. Em outro idioma, o script grava antes uma amostra nesse idioma, para não carregar o sotaque: o timbre muda e **não passou por teste de escuta**. Peça para a pessoa ouvir com atenção.

## Se a voz soar robótica

1. **Confira o idioma** em `--idioma`.
2. **Use uma voz de referência brasileira**, porque o modelo imita a referência: [outras-vozes.md](outras-vozes.md) ou [clonar-minha-voz.md](clonar-minha-voz.md).
3. **Ajuste o texto:** frases curtas e pontuação nas pausas.
4. **Aumente as tentativas** com `--tentativas 5`.

Se nada resolver, diga que o modelo tem limite e compare com a ElevenLabs.
