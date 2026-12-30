# Exemplo: narrar um vídeo pronto com a Libra (cafeteria fictícia)

Os comandos deste exemplo foram rodados de verdade, em um vídeo de teste de 10 segundos. Os números são os que apareceram.

**Pedido:** "Este é o vídeo da minha cafeteria, sem narração. Coloque uma voz feminina, em tom acolhedor."

**Uso:** comercial. O Voice Studio fica de fora. A escolhida é a `nina`, da Libra: voz calorosa, com licença que permite uso comercial.

**Roteiro com os tempos,** uma linha por cena:

    [0:00.3] Tem cheiro de bolo no ar!
    [0:03] Bolo de cenoura fresquinho, toda tarde.
    [0:07] Vem tomar um café com a gente?

**Conferir se cabe,** antes de pedir a aprovação:

    python scripts/estimar_duracao.py roteiro.txt

    1. fala cerca de 1.5s, cabem 2.7s
    2. fala cerca de 2.6s, cabem 4.0s
    3. fala cerca de 1.9s, até o fim do vídeo

Gravadas, as falas tiveram 1,7, 3,4 e 2,2 segundos. A estimativa erra um pouco: deixe folga.

**Gravar:**

    python scripts/narrar_conferido.py roteiro.txt --libra nina --saida narracao.mp3

    ok       1. Tem cheiro de bolo no ar!
    ok       2. Bolo de cenoura fresquinho, toda tarde.
    ok       3. Vem tomar um café com a gente?

**Pôr no vídeo:**

    python scripts/colocar_no_video.py video.mp4 roteiro.txt narracao.mp3 --saida video-narrado.mp4 --legendas legendas.srt

O vídeo novo ficou com os mesmos 10 segundos e a mesma imagem.

**Entrega:** mostrar o vídeo, oferecer a página `narracao-frases/escolher.html` e pedir para a pessoa assistir até o fim antes de publicar.
