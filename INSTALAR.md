# Como instalar a StoryVoz

[In English](INSTALL.md)

A skill segue o padrão aberto [Agent Skills](https://agentskills.io), usado por várias IAs. O que ela consegue fazer depende de onde você a usa:

| | Programa no computador | Site ou celular |
|---|---|---|
| Roteiro, ganchos e duração | Sim | Sim |
| Indicação de voz | Sim | Sim |
| Gravar e conferir a narração | Sim | Não |
| Legendas | Sincronizadas com o áudio | Com tempos aproximados |

## No computador

Precisa do [Git](https://git-scm.com/downloads) e do [Python](https://www.python.org/downloads/) 3.10 ou mais novo. Escolha o comando do seu programa e cole no terminal (no Windows, use o PowerShell).

**Codex, Antigravity, Gemini CLI, Cursor, GitHub Copilot, Windsurf (Devin Desktop) e OpenCode** leem a mesma pasta. Uma instalação serve para todos:

```
git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.agents/skills/storyvoz"
```

**Claude Code** e a aba Code do aplicativo do Claude:

```
git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.claude/skills/storyvoz"
```

**Antigravity IDE**, se a skill não aparecer com o primeiro comando:

```
git clone https://github.com/gabriellcs7/StoryVoz.git "$HOME/.gemini/config/skills/storyvoz"
```

Depois, feche e abra o programa e peça, em uma conversa nova: "me ajude a fazer a narração do meu Reels". Se ele não usar a skill, diga "use a skill storyvoz".

Prefere não usar o terminal? Peça à própria IA: "instale a skill https://github.com/gabriellcs7/StoryVoz na pasta .agents/skills/storyvoz do meu usuário".

**Pedidos de autorização:** alguns programas bloqueiam a internet e as pastas fora do projeto. Para gravar a narração, a skill pode precisar que você autorize.

### Atualizar

Troque a pasta, se tiver usado outra:

```
git -C "$HOME/.agents/skills/storyvoz" pull
```

## No navegador

Baixe o [storyvoz.zip](https://github.com/gabriellcs7/StoryVoz/releases/download/navegador/storyvoz.zip), a versão leve, sem as vozes. O "Download ZIP" do GitHub não serve aqui: ele traz áudios, que o Gemini recusa.

| IA | Onde enviar | Quem pode |
|---|---|---|
| [ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) | Plugins → Skills → Add → Upload from your computer | Planos Business, Enterprise, Healthcare e Edu |
| [Gemini](https://support.google.com/gemini?p=pn_skills) | Personalizar → Skills → Criar → Enviar | Maiores de 18 anos |
| [Claude](https://support.claude.com/en/articles/12512180-using-skills-in-claude) | Plugins → Add → Upload plugin, com a execução de código ligada | Todos os planos |

Os nomes dos botões podem mudar. Se o Gemini não aceitar o arquivo, extraia o zip e envie a pasta `storyvoz`.

**ChatGPT em plano pessoal, ou outra IA que aceite anexos:** anexe o `storyvoz.zip` na conversa e escreva "siga as instruções do SKILL.md deste arquivo". Vale só para aquela conversa.

## Se algo der errado

- **A skill não aparece:** confira se existe o arquivo `storyvoz/SKILL.md` dentro da pasta `skills`, sem uma pasta a mais no meio.
- **Falta um programa:** peça à IA para rodar `python scripts/verificar.py`, que mostra o que falta e como resolver.

Informações das páginas oficiais, consultadas em 28/12/2026: [Codex](https://developers.openai.com/codex/skills), [Antigravity](https://antigravity.google/docs/skills), [Gemini CLI](https://geminicli.com/docs/cli/skills/), [Cursor](https://cursor.com/docs/context/skills), [GitHub Copilot](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills), [Windsurf](https://docs.windsurf.com/windsurf/cascade/skills) e [OpenCode](https://opencode.ai/docs/skills/).
