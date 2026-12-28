# Google Gemini

Vozes do Google, pela internet, com uso gratuito limitado. Em dezembro de 2026, os modelos do Gemini ocupavam os três primeiros lugares na [votação de ouvintes em português do Brasil](https://voicearena.com/tts-leaderboard/brazilian-portuguese).

## Antes de usar

Conte à pessoa, em linguagem simples:

- Precisa de uma conta Google, de ter 18 anos ou mais e de criar uma chave.
- No uso gratuito, o Google [usa os textos e os áudios](https://ai.google.dev/gemini-api/terms) para melhorar os produtos dele. Não envie nada confidencial.
- O limite por dia é pequeno e varia por conta. A pessoa vê o dela na [página de limites](https://aistudio.google.com/rate-limit).
- **Uso comercial:** o Google não se diz dono do áudio, e os termos falam em uso profissional, mas não citam vídeos monetizados. A pessoa deve ler os termos e decidir.

## Chave

A própria pessoa cria a chave em [aistudio.google.com/apikey](https://aistudio.google.com/apikey) e guarda na variável de ambiente `GEMINI_API_KEY`. **Nunca peça que ela cole a chave na conversa.**

- **Windows:** no menu Iniciar, procure "Editar as variáveis de ambiente para sua conta", clique em Novo e preencha o nome `GEMINI_API_KEY` e a chave.
- **Mac e Linux:** acrescente `export GEMINI_API_KEY="..."` ao arquivo `~/.zshrc` ou `~/.bashrc`.

Depois, é preciso fechar e abrir o programa de IA em uso. Confira com `python scripts/verificar.py --para gemini`. Se a conta tiver cobrança ativada, o uso pode ser pago: avise.

## Vozes

| Masculinas | Femininas |
|---|---|
| `Puck`: animada | `Sulafat`: calorosa |
| `Charon`: informativa | `Kore`: firme |
| `Achird`: amigável | `Leda`: jovem |
| `Iapetus`: clara | `Laomedeia`: animada |

Todas falam vários idiomas, e o Gemini reconhece o idioma do texto. Há outras na [lista completa](https://ai.google.dev/gemini-api/docs/speech-generation#voices).

## Narrar

    python scripts/gerar_audio.py roteiro.txt --ferramenta gemini --voz Puck --saida narracao.mp3

Sem `--confirmar`, o script só mostra o aviso. Acrescente depois que a pessoa concordar.

- **Tom e ritmo:** `--estilo "warm and cheerful, slightly fast"`, em inglês. Ele não é lido em voz alta.
- O roteiro inteiro é gravado **de uma vez**, para gastar só uma gravação do dia. Por isso não há várias versões de cada frase.
- Se o limite acabar, `--modelo-gemini lite` usa outro modelo, com limite próprio.

Meça o resultado, sem gastar mais nada:

    python scripts/narrar_conferido.py roteiro.txt --so-conferir narracao.mp3

Se algo sair errado, ajuste o texto ou a [pronúncia](pronuncia.md) e pergunte antes de gastar outra gravação.
