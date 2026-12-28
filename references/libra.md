# Libra

Oito vozes gratuitas que rodam no computador da pessoa. Não precisam de chave, de internet nem do Voice Studio, e não têm limite por dia. A [licença](https://huggingface.co/Ekam/Libra-TTS) (Apache 2.0) permite uso comercial.

| Masculinas | Femininas |
|---|---|
| `omar`: grave | `nina`: calorosa |
| `jon`: clara | `sofia`: suave |
| `bob`: de contador de histórias | `aliya`: encorpada |
| `sam`: mais aguda | `maya`: aconchegante |

As oito falam português, inglês, espanhol, francês e italiano. As amostras em português e inglês estão em [vozes/libra](../vozes/libra).

## Preparar

    python scripts/verificar.py --para libra

Se faltar a Libra, peça o aval antes: o download é de 1,7 GB, uma vez só.

    python scripts/libra.py baixar

Se a internet cair, rode de novo: ele continua de onde parou. Tudo fica em `.storyvoz/libra`, na pasta da pessoa. Para desinstalar, basta apagar essa pasta.

## Narrar

    python scripts/narrar_conferido.py roteiro.txt --libra omar --saida narracao.mp3

Não use `--confirmar`, que é só do Voice Studio. A conferência, a página de escolha e a troca de uma frase só funcionam como em [conferencia.md](conferencia.md).

- **Tempo:** em um notebook comum, sem usar a placa de vídeo, um vídeo de 20 segundos leva alguns minutos. Avise antes. Para rascunhos, use `--rapido`.
- **Palavras em inglês** no meio do português são o ponto fraco. "Skill" já é corrigida sozinha. Para outras, ensine a fala em [pronuncia.md](pronuncia.md).
- **Pausas longas** aparecem às vezes, mais no `omar` e no `bob`. A conferência avisa, e dá para escolher outra versão da frase.
