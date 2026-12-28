# Vários roteiros de uma vez

Para quando a pessoa quer narrar uma série de vídeos com a mesma voz.

## Antes de começar

1. Ajuste **todos** os roteiros e peça a aprovação deles juntos.
2. Salve cada um em um `.txt`, com nomes diferentes, em uma pasta só deles. O nome do arquivo vira o nome do áudio.
3. Se for usar o Voice Studio, faça a pergunta dele **uma vez** para a fila toda.
4. Se for uma voz nova, narre primeiro o roteiro mais curto e espere a pessoa aprovar. Assim ela não descobre no fim que não gostou da voz.
5. Avise que vai demorar e que o computador precisa ficar ligado. Se for o Voice Studio, ele precisa ficar aberto.

## Narrar

    python scripts/narrar_varios.py pasta-dos-roteiros --pasta narracoes --confirmar --padrao feminina-jovem

Com a Libra, troque `--confirmar --padrao feminina-jovem` por `--libra omar`. O Gemini não entra na fila, por causa do limite por dia.

Aceita as mesmas opções de voz de `narrar_conferido.py`: `--libra`, `--padrao`, `--voz`, `--idioma`, `--ritmo`, `--amostra` com `--texto-amostra`, `--tentativas` e `--rapido`. Rode em segundo plano, se puder.

- Depois de cada narração, o script calcula quanto falta.
- Se um roteiro falhar, os outros continuam.
- **Se algo parar no meio, rode o mesmo comando.** Ele pula o que está pronto e continua da última frase gravada.
- Se um roteiro mudar depois de narrado, use `--aproveitar`, como em [conferencia.md](conferencia.md). A fila não regrava áudios que já existem.

## Entregar

Mostre a lista do resumo e aponte as narrações com frases para **CONFERIR**. Cada uma tem a própria página de escolha, na pasta `nome-frases`.
