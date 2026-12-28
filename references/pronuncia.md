# Dicionário de pronúncia

Use quando a voz falar errado um nome, uma sigla ou uma palavra.

    python scripts/pronuncia.py adicionar "Story Voz" "Stóri Vóz"
    python scripts/pronuncia.py listar
    python scripts/pronuncia.py remover "Story Voz"

- `narrar_conferido.py` e `gerar_audio.py` aplicam o dicionário sozinhos.
- Na Libra, em português, "skill" já vem corrigida. Se a pessoa ensinar outra forma, vale a dela.
- O roteiro e as legendas continuam com a escrita correta.
- Escreva a fala como um brasileiro leria. Gere o áudio de novo, peça para a pessoa ouvir e ajuste se preciso.
- O dicionário fica em `.storyvoz/pronuncia.json`, na pasta da pessoa, e vale para todos os vídeos dela.
