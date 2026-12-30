"""Page to listen to the versions of each phrase and choose your favorites."""
import argparse
import base64
import html
import json
import subprocess
import sys

import saved_phrases

NOME = "choose.html"

ESTILO = """
:root { color-scheme: light dark; --linha: #8886; --destaque: #0b6bcb; }
@media (prefers-color-scheme: dark) { :root { --destaque: #7ab8ff; } }
body { font: 1rem/1.5 system-ui, sans-serif; max-width: 44rem; margin: 2rem auto 9rem; padding: 0 1rem; }
fieldset { border: 1px solid var(--linha); border-radius: 8px; margin: 0 0 1rem; }
legend { font-weight: 600; padding: 0 .4rem; }
label { display: flex; flex-wrap: wrap; align-items: center; gap: .3rem .6rem; padding: .3rem 0; }
label:has(:checked) span { color: var(--destaque); font-weight: 600; }
label audio { flex: 1 1 14rem; min-width: 0; height: 2.4rem; }
small { flex-basis: 100%; padding-left: 1.7rem; }
footer { position: fixed; inset: auto 0 0; background: Canvas; border-top: 1px solid var(--linha); padding: .8rem 1rem; }
footer div { max-width: 44rem; margin: auto; display: flex; flex-wrap: wrap; gap: .5rem; }
#pedido { resize: none; flex: 1 1 100%; font: inherit; padding: .5rem; box-sizing: border-box; min-width: 0; }
button { font: inherit; padding: .5rem 1rem; }
"""

# As falas da página, que o navegador monta conforme as escolhas.
FALAS = ("version {v} for phrase {n}", "use ", "redo phrases ", "redo phrase ", ". Then, ",
         "In the narration {nome}: {pedido}.", "No changes: the narration stays as it is.",
         "Copied", "Copy request")
SCRIPT = """
const frases = [...document.querySelectorAll('fieldset')];
const pedido = document.getElementById('pedido');
const tocar = document.getElementById('tocar');
const marcada = f => f.querySelector('input:checked');

function atualizar() {
  const trocas = frases.filter(f => marcada(f).value !== f.dataset.atual && marcada(f).value !== 'refazer')
    .map(f => FALAS[0].replace('{v}', marcada(f).value).replace('{n}', f.dataset.numero));
  const refazer = frases.filter(f => marcada(f).value === 'refazer').map(f => f.dataset.numero);
  const partes = [];
  if (trocas.length) partes.push(FALAS[1] + trocas.join('; '));
  if (refazer.length) partes.push(FALAS[refazer.length > 1 ? 2 : 3] + refazer.join(', '));
  pedido.value = partes.length
    ? FALAS[5].replace('{pedido}', () => partes.join(FALAS[4])).replace('{nome}', () => document.body.dataset.narracao)
    : FALAS[6];
}
document.addEventListener('change', atualizar);

// Um áudio por vez.
document.addEventListener('play', e => {
  document.querySelectorAll('audio').forEach(a => { if (a !== e.target) a.pause(); });
}, true);

let vez = 0;
tocar.addEventListener('click', async () => {
  const esta = ++vez;
  for (const f of frases) {
    const audio = marcada(f).closest('label').querySelector('audio');
    if (!audio) continue;
    audio.currentTime = 0;
    try { await audio.play(); } catch { return; }
    f.scrollIntoView({block: 'nearest'});
    await new Promise(fim => {
      audio.addEventListener('ended', fim, {once: true});
      audio.addEventListener('pause', () => { if (!audio.ended) vez++; fim(); }, {once: true});
    });
    if (esta !== vez) return;
    await new Promise(fim => setTimeout(fim, 250));
  }
});

document.getElementById('copiar').addEventListener('click', async e => {
  pedido.select();
  try { await navigator.clipboard.writeText(pedido.value); } catch { document.execCommand('copy'); }
  e.target.textContent = FALAS[7];
  setTimeout(() => { e.target.textContent = FALAS[8]; }, 1500);
});
// O navegador pode restaurar as marcações ao recarregar; o pedido acompanha.
addEventListener('pageshow', atualizar);
"""


def embutir(arquivo):
    """O áudio vai dentro da página, que assim toca em qualquer navegador."""
    mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arquivo), "-b:a", "96k",
                          "-f", "mp3", "-"], capture_output=True, check=True).stdout
    return "data:audio/mpeg;base64," + base64.b64encode(mp3).decode()


def opcoes(numero, frase, audio):
    linhas = []
    for vez, versao in enumerate(frase["versoes"], 1):
        atual = vez == frase["escolhida"]
        avisos = "; ".join(versao["problemas"])
        linhas.append(
            f'<label><input type="radio" name="f{numero}" value="{vez}"{" checked" if atual else ""}>'
            f'<span>Version {vez}{" (in use)" if atual else ""}</span>'
            f'<audio controls preload="none" src="{html.escape(audio(versao["arquivo"]))}"></audio>'
            + (f"<small>Warning: {html.escape(avisos)}</small>" if avisos else "") + "</label>")
    linhas.append(f'<label><input type="radio" name="f{numero}" value="refazer">'
                  f"<span>None: record again</span></label>")
    return "\n".join(linhas)


def montar_pagina(dados, narracao, audio):
    """`audio` transforma o nome de um arquivo no endereço usado pela página."""
    blocos = "\n".join(
        f'<fieldset data-numero="{numero}" data-atual="{frase["escolhida"]}">'
        f'<legend>{numero}. {html.escape(frase.get("frase") or frase["falada"])}</legend>\n'
        f"{opcoes(numero, frase, audio)}\n</fieldset>"
        for numero, frase in sorted(dados["frases"].items(), key=lambda par: int(par[0])))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>StoryVoz: Choose the versions</title>
<style>{ESTILO}</style>
</head>
<body data-narracao="{html.escape(narracao)}">
<h1>Choose the versions</h1>
<p>Listen and select the one that sounds best for each phrase. Then copy the request and paste it into the chat with the AI.</p>
{blocos}
<footer><div>
<textarea id="pedido" rows="2" readonly aria-label="Request to paste into the chat"></textarea>
<button id="tocar" type="button">Play everything with these choices</button>
<button id="copiar" type="button">Copy request</button>
</div></footer>
<script>const FALAS = {json.dumps(FALAS)};{SCRIPT}</script>
</body>
</html>
"""


def salvar(pasta, dados, narracao):
    destino = pasta / NOME
    destino.write_text(montar_pagina(dados, narracao, lambda nome: embutir(pasta / nome)),
                       encoding="utf-8")
    return destino


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("narration",
                        help="audio made by narrate.py, or the folder of phrases")
    args = parser.parse_args()
    try:
        pasta, dados = saved_phrases.abrir(args.narration)
    except (OSError, ValueError):
        sys.exit("The saved phrases for this narration were not found.")
    nome = pasta.name.removesuffix("-phrases").removesuffix("-frases")
    try:
        print(f"Page saved to {salvar(pasta, dados, nome)}")
    except (OSError, subprocess.CalledProcessError):
        sys.exit("Could not build the page. Check that ffmpeg is installed.")


if __name__ == "__main__":
    main()
