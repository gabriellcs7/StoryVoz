"""Page to listen to the versions of each phrase and choose your favorites."""
import argparse
import base64
import html
import json
import subprocess
import sys

import saved_phrases

PAGE_NAME = "choose.html"

STYLE = """
:root { color-scheme: light dark; --line: #8886; --accent: #0b6bcb; }
@media (prefers-color-scheme: dark) { :root { --accent: #7ab8ff; } }
body { font: 1rem/1.5 system-ui, sans-serif; max-width: 44rem; margin: 2rem auto 9rem; padding: 0 1rem; }
fieldset { border: 1px solid var(--line); border-radius: 8px; margin: 0 0 1rem; }
legend { font-weight: 600; padding: 0 .4rem; }
label { display: flex; flex-wrap: wrap; align-items: center; gap: .3rem .6rem; padding: .3rem 0; }
label:has(:checked) span { color: var(--accent); font-weight: 600; }
label audio { flex: 1 1 14rem; min-width: 0; height: 2.4rem; }
small { flex-basis: 100%; padding-left: 1.7rem; }
footer { position: fixed; inset: auto 0 0; background: Canvas; border-top: 1px solid var(--line); padding: .8rem 1rem; }
footer div { max-width: 44rem; margin: auto; display: flex; flex-wrap: wrap; gap: .5rem; }
#request { resize: none; flex: 1 1 100%; font: inherit; padding: .5rem; box-sizing: border-box; min-width: 0; }
button { font: inherit; padding: .5rem 1rem; }
"""

# The texts of the page, which the browser assembles according to the choices.
MESSAGES = ("version {v} for phrase {n}", "use ", "redo phrases ", "redo phrase ", ". Then, ",
            "In the narration {name}: {request}.", "No changes: the narration stays as it is.",
            "Copied", "Copy request")
SCRIPT = """
const phrases = [...document.querySelectorAll('fieldset')];
const request = document.getElementById('request');
const play = document.getElementById('play');
const selected = f => f.querySelector('input:checked');

function update() {
  const swaps = phrases.filter(f => selected(f).value !== f.dataset.current && selected(f).value !== 'redo')
    .map(f => MESSAGES[0].replace('{v}', selected(f).value).replace('{n}', f.dataset.number));
  const redo = phrases.filter(f => selected(f).value === 'redo').map(f => f.dataset.number);
  const parts = [];
  if (swaps.length) parts.push(MESSAGES[1] + swaps.join('; '));
  if (redo.length) parts.push(MESSAGES[redo.length > 1 ? 2 : 3] + redo.join(', '));
  request.value = parts.length
    ? MESSAGES[5].replace('{request}', () => parts.join(MESSAGES[4])).replace('{name}', () => document.body.dataset.narration)
    : MESSAGES[6];
}
document.addEventListener('change', update);

// One audio at a time.
document.addEventListener('play', e => {
  document.querySelectorAll('audio').forEach(a => { if (a !== e.target) a.pause(); });
}, true);

let run = 0;
play.addEventListener('click', async () => {
  const thisRun = ++run;
  for (const f of phrases) {
    const audio = selected(f).closest('label').querySelector('audio');
    if (!audio) continue;
    audio.currentTime = 0;
    try { await audio.play(); } catch { return; }
    f.scrollIntoView({block: 'nearest'});
    await new Promise(done => {
      audio.addEventListener('ended', done, {once: true});
      audio.addEventListener('pause', () => { if (!audio.ended) run++; done(); }, {once: true});
    });
    if (thisRun !== run) return;
    await new Promise(done => setTimeout(done, 250));
  }
});

document.getElementById('copy').addEventListener('click', async e => {
  request.select();
  try { await navigator.clipboard.writeText(request.value); } catch { document.execCommand('copy'); }
  e.target.textContent = MESSAGES[7];
  setTimeout(() => { e.target.textContent = MESSAGES[8]; }, 1500);
});
// The browser may restore the selections on reload; the request follows them.
addEventListener('pageshow', update);
"""


def embed(file):
    """The audio goes inside the page, so it plays in any browser."""
    mp3 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(file), "-b:a", "96k",
                          "-f", "mp3", "-"], capture_output=True, check=True).stdout
    return "data:audio/mpeg;base64," + base64.b64encode(mp3).decode()


def options(number, phrase, audio):
    lines = []
    for option, version in enumerate(phrase["versions"], 1):
        current = option == phrase["chosen"]
        warnings = "; ".join(version["problems"])
        lines.append(
            f'<label><input type="radio" name="f{number}" value="{option}"{" checked" if current else ""}>'
            f'<span>Version {option}{" (in use)" if current else ""}</span>'
            f'<audio controls preload="none" src="{html.escape(audio(version["file"]))}"></audio>'
            + (f"<small>Warning: {html.escape(warnings)}</small>" if warnings else "") + "</label>")
    lines.append(f'<label><input type="radio" name="f{number}" value="redo">'
                 f"<span>None: record again</span></label>")
    return "\n".join(lines)


def build_page(data, narration, audio):
    """`audio` turns a file name into the address used by the page."""
    blocks = "\n".join(
        f'<fieldset data-number="{number}" data-current="{phrase["chosen"]}">'
        f'<legend>{number}. {html.escape(phrase.get("phrase") or phrase["spoken"])}</legend>\n'
        f"{options(number, phrase, audio)}\n</fieldset>"
        for number, phrase in sorted(data["phrases"].items(), key=lambda pair: int(pair[0])))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>StoryVoz: Choose the versions</title>
<style>{STYLE}</style>
</head>
<body data-narration="{html.escape(narration)}">
<h1>Choose the versions</h1>
<p>Listen and select the one that sounds best for each phrase. Then copy the request and paste it into the chat with the AI.</p>
{blocks}
<footer><div>
<textarea id="request" rows="2" readonly aria-label="Request to paste into the chat"></textarea>
<button id="play" type="button">Play everything with these choices</button>
<button id="copy" type="button">Copy request</button>
</div></footer>
<script>const MESSAGES = {json.dumps(MESSAGES)};{SCRIPT}</script>
</body>
</html>
"""


def save(folder, data, narration):
    destination = folder / PAGE_NAME
    destination.write_text(build_page(data, narration, lambda name: embed(folder / name)),
                           encoding="utf-8")
    return destination


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("narration",
                        help="audio made by narrate.py, or the folder of phrases")
    args = parser.parse_args()
    try:
        folder, data = saved_phrases.open_saved(args.narration)
    except (OSError, ValueError):
        sys.exit("The saved phrases for this narration were not found.")
    name = folder.name.removesuffix("-phrases").removesuffix("-frases")
    try:
        print(f"Page saved to {save(folder, data, name)}")
    except (OSError, subprocess.CalledProcessError):
        sys.exit("Could not build the page. Check that ffmpeg is installed.")


if __name__ == "__main__":
    main()
