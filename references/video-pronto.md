# Narrar um vídeo que já está pronto

Use quando a pessoa mandar um vídeo sem narração. Cada fala entra no tempo da cena dela, e a imagem não muda. A skill **não corta o vídeo nem põe música**.

## 1. Veja as cenas

Descubra a duração e olhe um quadro por segundo:

    ffmpeg -i video.mp4 -vf "fps=1,scale=216:-1,tile=8x4" quadros%d.png

Anote o segundo em que cada cena começa. Se você não puder ver imagens, peça esses tempos à pessoa. Pergunte também se o vídeo já tem alguém falando: duas vozes juntas não funcionam.

## 2. Escreva o roteiro com os tempos

Uma linha por cena, com o tempo entre colchetes. Pode ter décimos, e tudo o que estiver na linha é falado de uma vez:

    [0:00.3] Tem cheiro de bolo no ar!
    [0:03] Bolo de cenoura fresquinho, toda tarde.
    [0:07] Vem tomar um café com a gente?

Comece cada fala um pouco depois de a cena aparecer, e use o que já está escrito na tela. Veja se cabe:

    python scripts/estimar_duracao.py roteiro.txt

Encurte as falas marcadas com **PASSA**. A última não é medida, porque depende da duração do vídeo: confira você. Depois, peça a aprovação do texto.

## 3. Grave

Escolha a voz pelo passo 3 do `SKILL.md`. Funciona com a Libra e com o Voice Studio, que gravam uma fala por vez:

    python scripts/narrar_conferido.py roteiro.txt --libra nina --saida narracao.mp3

O `narracao.mp3` serve só para ouvir: os tempos valem no próximo passo. Gemini e ElevenLabs gravam o texto inteiro de uma vez, então não servem aqui. Com elas, entregue o áudio para a pessoa encaixar no editor.

## 4. Ponha no vídeo

    python scripts/colocar_no_video.py video.mp4 roteiro.txt narracao.mp3 --saida video-narrado.mp4 --legendas legendas.srt

- O original não é alterado. O som dele fica mais baixo durante as falas; para tirar, use `--sem-som-original`.
- **Se uma fala não couber,** o vídeo não é criado, e o script diz qual é e quanto passa. Às vezes outra versão já gravada cabe, e ele indica qual.
- Para mudar só os tempos, edite o roteiro e rode este passo de novo, sem gravar nada.
- Para mudar uma fala, use `--aproveitar`, como em [conferencia.md](conferencia.md).
- `--legendas` é opcional. Se o vídeo já tem o texto na tela, talvez não precise.

Peça para a pessoa assistir ao resultado inteiro antes de publicar.
