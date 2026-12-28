# ElevenLabs

Os scripts rodam a partir da pasta da skill. A chave vem da variável de ambiente `ELEVENLABS_API_KEY`: nunca peça que a pessoa a cole na conversa. Para saber se ela já está configurada, rode `python scripts/verificar.py --para elevenlabs`.

## Buscar vozes

    python scripts/buscar_vozes.py --idioma pt --genero female --saida vozes.json

- `--idioma`: `pt`, `en`, `es`, `fr` ou `it`. Para um sotaque, acrescente `--local`, como `en-US` ou `es-MX`.
- Se não vier nada, repita com `--local ""`.
- Se não houver chave ou a busca falhar, indique a [biblioteca de vozes](https://elevenlabs.io/app/voice-library) com os filtros a usar. Não invente vozes.

Apresente o resultado como em [recomendacao.md](recomendacao.md).

## Ouvir lado a lado

Deixe em `vozes.json` só as vozes que vai recomendar e rode:

    python scripts/pagina_comparativa.py vozes.json --saida vozes.html

## Gerar o áudio (só se a pessoa pedir)

    python scripts/gerar_audio.py roteiro.txt --voz VOICE_ID --saida narracao.mp3

Isso **gasta créditos**. Sem `--confirmar`, o script só mostra o tamanho do texto: mostre à pessoa e acrescente `--confirmar` depois que ela concordar.

Para deixar o áudio no volume das redes (precisa do `ffmpeg`):

    python scripts/volume.py narracao.mp3 --saida narracao-volume.mp3

Para medir defeitos no áudio pronto, sem gastar mais nada, use `narrar_conferido.py --so-conferir`, explicado em [conferencia.md](conferencia.md).
