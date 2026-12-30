# Narração conferida (Libra e Voice Studio)

Use sempre que for entregar uma narração da Libra ou do Voice Studio. Com o Voice Studio aberto:

    python scripts/narrar_conferido.py roteiro.txt --confirmar --padrao feminina-jovem --saida narracao.mp3

Com a Libra, troque `--confirmar --padrao feminina-jovem` por `--libra omar`. Nela, o `--confirmar` dos exemplos abaixo não é necessário.

Troque `--padrao` por `--voz "Minha Voz"` para um perfil, ou por `--amostra` e `--texto-amostra` para uma voz escolhida em [outras-vozes.md](outras-vozes.md).

## O que ele faz

1. Separa o roteiro em frases; a pergunta vai junto com a resposta.
2. Grava cada frase 3 vezes (`--tentativas`), ou até o dobro se nenhuma passar. Enquanto grava uma, já confere a anterior.
3. Transcreve cada gravação e procura pronúncia diferente, travamento, demora, fala arrastada ou atropelada, palavra pouco clara e pergunta que soa como afirmação.
4. Junta as melhores com a mesma pausa e o mesmo volume, perto de -14 LUFS, a referência usada pelas redes.

No Voice Studio, conte com cerca de meio minuto por frase com placa de vídeo, e bem mais sem ela. Avise a pessoa antes de começar.

**Para rascunhos**, acrescente `--rapido`: fica com a primeira versão aprovada de cada frase e leva cerca da metade do tempo. Serve para testar ganchos e ritmo. Na versão final, grave sem ele, para escolher entre três.

## Escolher de ouvido

A nota do script mede defeitos, mas só a pessoa sabe qual versão soa melhor. Ao lado de `narracao.mp3` fica a pasta `narracao-frases`, com todas as versões gravadas e a página `escolher.html`. Abra ou mostre essa página à pessoa. Nela dá para ouvir as versões de cada frase, marcar as preferidas e copiar um pedido como "use a versão 3 na frase 2".

Com a escolha:

    python scripts/narrar_conferido.py roteiro.txt --aproveitar narracao.mp3 --escolher 2:3 5:1 --saida narracao-2.mp3

Trocar de versão leva segundos: não grava nada nem usa o Voice Studio. Se a pessoa também pedir para refazer alguma frase, acrescente `--refazer` e `--confirmar` no mesmo comando.

Não apague a pasta: é ela que permite mudar um trecho sem gravar tudo.

## Refazer só uma frase

Se a pessoa não gostar da frase 3:

    python scripts/narrar_conferido.py roteiro.txt --confirmar --aproveitar narracao.mp3 --refazer 3 --saida narracao-2.mp3

- Os números são os que o script mostra ao gravar. Dá para pedir vários: `--refazer 3 5`.
- Se o texto ou a pronúncia de uma frase mudou, não precisa de `--refazer`: o script grava só o que está diferente.
- A voz, o idioma e o ritmo continuam os mesmos.
- Se o Voice Studio cair no meio, as frases prontas ficam guardadas: use a pasta em `--aproveitar` para continuar.

Refaça as legendas depois, porque os tempos mudam.

## Depois

- Linhas com **CONFERIR** ainda têm um defeito medido. Mostre à pessoa. Para pronúncia, use o dicionário ([pronuncia.md](pronuncia.md)) ou reescreva a frase, e refaça só essa frase.
- **A conferência não garante uma narração perfeita.** A transcrição também erra e não julga se a voz soa natural. Peça sempre para a pessoa ouvir.
- **"Pergunta: pode ter soado como afirmação"** é uma pista, tirada da pontuação que a transcrição ouviu. Se as versões continuarem assim, mude a frase para a pergunta ficar clara nas palavras, como "Você quer mais?" no lugar de "Quer mais?".
- Os limites de ritmo foram ajustados em português. Em outros idiomas, trate os avisos de fala arrastada ou atropelada como dica.

## Requisitos

`python scripts/verificar.py --para voicestudio` (ou `--para libra`) mostra o que falta e como instalar.

`ffmpeg` e `faster-whisper` (`pip install faster-whisper`). A primeira vez baixa um modelo de cerca de 500 MB: peça o aval da pessoa antes de usar `--baixar-modelo`.

Para medir um áudio pronto, inclusive da ElevenLabs ou do Gemini, sem gravar nada:

    python scripts/narrar_conferido.py roteiro.txt --so-conferir narracao.mp3
