"""Saves the phrases of a narration, to redo only the ones that need it."""
import json
import shutil
from pathlib import Path

INDEX = "narration.json"
# Portuguese names used until December 2026: old narrations still open.
OLD_INDEX = "narracao.json"
OLD_PACES = {"lento": "slow", "rapido": "fast"}
OLD_KEYS = {"motor": "engine", "voz": "voice", "genero": "gender", "idioma": "language",
            "ritmo": "pace", "amostra": "sample", "texto_amostra": "sample_text",
            "completa": "complete", "frases": "phrases", "frase": "phrase", "falada": "spoken",
            "versoes": "versions", "escolhida": "chosen", "semente": "seed", "arquivo": "file",
            "problemas": "problems"}


def folder_for(narration):
    """The folder of phrases that goes with a narration (or the folder itself)."""
    narration = Path(narration)
    return narration if narration.is_dir() else narration.with_name(f"{narration.stem}-phrases")


def translate_keys(data):
    return {OLD_KEYS.get(key, key): value for key, value in data.items()}


def open_saved(narration):
    """Returns the folder and the saved data."""
    folder = folder_for(narration)
    if not folder.is_dir():
        folder = folder.with_name(f"{Path(narration).stem}-frases")
    index_path = folder / INDEX
    if not index_path.is_file():
        index_path = folder / OLD_INDEX
    data = json.loads(index_path.read_text(encoding="utf-8"), object_hook=translate_keys)
    data["pace"] = OLD_PACES.get(data.get("pace"), data.get("pace", "normal"))
    for phrase in data["phrases"].values():
        if "versions" not in phrase:    # old narrations kept only the chosen one
            phrase["versions"] = [{"file": phrase["file"], "problems": phrase["problems"]}]
            phrase["chosen"] = 1
    return folder, data


class SavedPhrases:
    """Saves after each finished phrase, so nothing is lost if something fails halfway."""

    def __init__(self, folder, voice, gender, language, sample=None, pace="normal",
                 engine="voicestudio"):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True)
        self.data = {"engine": engine, "voice": voice, "gender": gender, "language": language,
                     "pace": pace, "sample": None, "sample_text": None, "complete": False, "phrases": {}}
        if sample:
            name = f"sample{Path(sample[0]).suffix}"
            shutil.copyfile(sample[0], self.folder / name)
            self.data.update(sample=name, sample_text=sample[1])
        self.save()

    def save(self):
        (self.folder / INDEX).write_text(
            json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")

    def add_phrase(self, number, phrase, spoken, versions, chosen, seed, copy=shutil.copyfile):
        """`versions` has pairs (file, problems); `chosen` counts from 1."""
        saved = []
        for option, (file, problems) in enumerate(versions, 1):
            name = f"{number:02d}-{option}.wav"
            copy(file, self.folder / name)
            saved.append({"file": name, "problems": problems})
        self.data["phrases"][str(number)] = {
            "phrase": phrase, "spoken": spoken, "versions": saved,
            "chosen": chosen, "seed": seed}
        self.save()

    def finish(self):
        """Marks that the final audio was made; without it, you can continue where it stopped."""
        self.data["complete"] = True
        self.save()

    def files(self):
        """The chosen files, in script order."""
        phrases = self.data["phrases"]
        return [self.folder / f["versions"][f["chosen"] - 1]["file"]
                for _, f in sorted(phrases.items(), key=lambda pair: int(pair[0]))]


def choose(phrases, choices):
    """Changes the version used in each phrase. `choices` has texts like "2:3"."""
    for choice in choices:
        number, _, version = choice.partition(":")
        if number not in phrases:
            raise ValueError(f"there is no phrase {number or '?'} in this narration")
        total = len(phrases[number]["versions"])
        if not (version.isdecimal() and 1 <= int(version) <= total):
            raise ValueError(f"phrase {number} has {total} versions; use, for example, {number}:1")
        phrases[number]["chosen"] = int(version)


def split_reused(items, saved, redo=()):
    """Splits the items (number, phrase, spoken) into reused and pending.

    A phrase is only reused if its speech didn't change, even if it moved.
    Pending ones carry the last seed used, so the new version comes out different.
    """
    by_speech = {}
    for data in saved.values():
        by_speech.setdefault(data["spoken"], []).append(data)
    reused, pending = [], []
    for item in items:
        matches = by_speech.get(item[2])
        data = matches.pop(0) if matches else None
        if data and item[0] not in redo:
            reused.append((item, data))
        else:
            pending.append((item, data["seed"] if data else 0))
    return reused, pending
