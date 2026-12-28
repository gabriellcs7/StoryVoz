# Preferências

Guardam o que se repete de um vídeo para o outro, em `.storyvoz/preferencias.json`, na pasta da pessoa no computador. Nada vai para a internet.

    python scripts/preferencias.py mostrar
    python scripts/preferencias.py guardar voz=feminina-jovem tom=animado plataforma=Reels duracao=30
    python scripts/preferencias.py esquecer tom

`esquecer` sem nenhum campo apaga todas.

Campos: `ferramenta`, `voz`, `idioma`, `plataforma`, `duracao`, `tom`, `ritmo`, `publico` e `comercial`. Em `voz`, use o nome da voz padrão (`feminina-jovem`), da Libra (`omar`), do Gemini (`Puck`), de um perfil do Voice Studio ou o ID da ElevenLabs.

## Como usar

- **No começo**, resuma o que está guardado em uma frase e pergunte só o que falta: "Vou usar a sua voz, em tom animado, para um Reels de 30 segundos. Qual é o tema?"
- **O pedido do momento vale mais** que a preferência. Se a pessoa pedir outra voz desta vez, use a outra e não mude o que está guardado.
- **Uso comercial:** se estiver guardado "não", mas o vídeo parecer vender ou divulgar algo, pergunte de novo. Isso muda a licença.
- **A pergunta do Voice Studio continua obrigatória**, mesmo com a ferramenta guardada.

## Quando guardar

Depois da entrega, se ainda não houver preferências ou se algo mudou, ofereça: "Quer que eu guarde essas escolhas para os próximos vídeos?" Guarde só depois do sim, e só o que a pessoa escolheu. Nunca guarde senhas, chaves ou dados pessoais.
