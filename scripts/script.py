"""Reads the script, with clear messages when something goes wrong."""
import re
import sys

TIME_MARK = re.compile(r"\[(?:(\d+):)?(\d+):(\d{2}(?:[.,]\d+)?)\]\s*")


def decode(raw):
    """Accepts UTF-8 and also what Notepad and PowerShell may save."""
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16")
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("cp1252", errors="replace")


def split_times(text):
    """Removes marks like [0:03] from the start of the lines. Returns (text, seconds).

    Without marks, the seconds are None. With them, each line is the speech of a scene.
    """
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    marks = [TIME_MARK.match(line) for line in lines]
    if not any(marks):
        return text, None
    times, speeches = [], []
    for number, (line, mark) in enumerate(zip(lines, marks), 1):
        speech = line[mark.end():] if mark else ""
        if not speech:
            raise ValueError(f"line {number} needs a time and some speech, like: [0:03] Hello.")
        hours, minutes, seconds = mark.groups()
        time = int(hours or 0) * 3600 + int(minutes) * 60 + float(seconds.replace(",", "."))
        if times and time <= times[-1]:
            raise ValueError(f"the time of line {number} must come after the previous one")
        times.append(time)
        speeches.append(speech)
    return "\n".join(speeches), times


def read_with_times(path):
    try:
        with open(path, "rb") as file:
            text = decode(file.read()).strip()
    except OSError:
        sys.exit(f"Could not open the file {path}.")
    if not text:
        sys.exit("The script is empty.")
    try:
        return split_times(text)
    except ValueError as error:
        sys.exit(f"In the script, {error}.")


def read(path):
    return read_with_times(path)[0]
