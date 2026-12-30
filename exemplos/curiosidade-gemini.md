# Exemplo: Shorts de curiosidade com o Google Gemini (fictício)

Mostra o caminho esperado. Não foi gravado, porque o Gemini precisa da chave de cada pessoa.

**Pedido:** "Quero narrar um Shorts de curiosidade sobre o mel. Não quero instalar nada pesado."

**Uso:** pessoal, sem venda nem monetização.

**Roteiro aprovado:**
> Sabia que o mel quase não estraga? Ele tem pouca água, e isso dificulta a vida das bactérias. Guarde bem fechado, longe da umidade.

**Voz:** `Puck`, do Gemini: animada, sem ocupar espaço no computador.

**Avisar antes,** e esperar a resposta:

- No uso gratuito, o Google usa os textos e os áudios para melhorar os produtos dele.
- Há um limite pequeno por dia.
- A própria pessoa cria a chave e guarda no computador. Ela nunca vai na conversa.

**Conferir se está tudo pronto:**

    python scripts/verificar.py --para gemini

**Gravar,** depois do sim:

    python scripts/gerar_audio.py roteiro.txt --ferramenta gemini --voz Puck --estilo "curious and upbeat" --confirmar --saida narracao.mp3

**Conferir o áudio,** sem gastar outra gravação:

    python scripts/narrar_conferido.py roteiro.txt --so-conferir narracao.mp3

**Entrega:** mostrar o áudio, contar os defeitos encontrados, se houver, e pedir para a pessoa ouvir. Cada nova gravação gasta o limite do dia: pergunte antes de refazer.
