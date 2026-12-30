"""Builds storyvoz.zip, the light version for AIs used in the browser.

They can't record the narration and some refuse audio files. So it only has the guides
and the scripts that work offline and without installing anything.
"""
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ("check.py", "estimate_duration.py", "generate_captions.py",
           "hard_words.py", "pronunciation.py", "script.py", "sync.py")


def contents():
    """Path inside the package -> source file."""
    files = [ROOT / "SKILL.md", *sorted((ROOT / "references").rglob("*.md")),
             *(ROOT / "scripts" / name for name in SCRIPTS)]
    items = {file.relative_to(ROOT).as_posix(): file for file in files}
    items["LICENSE.txt"] = ROOT / "LICENSE"    # a file without an extension may be refused
    return items


def build(destination):
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as package:
        for name, source in contents().items():
            # The folder must have the same name as the skill.
            package.write(source, f"storyvoz/{name}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    destination = Path(sys.argv[1] if len(sys.argv) > 1 else "storyvoz.zip")
    build(destination)
    print(f"Package saved to {destination} ({destination.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
