"""Sets the caption times using the pauses in the audio."""
import re
import subprocess


def parse_silences(output):
    """Reads the output of ffmpeg's silencedetect filter: duration and silences."""
    match = re.search(r"Duration: (\d+):(\d+):([\d.]+)", output)
    if not match:
        raise ValueError("could not read the audio duration")
    hours, minutes, seconds = match.groups()
    duration = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    starts = [max(0.0, float(x)) for x in re.findall(r"silence_start: (-?[\d.]+)", output)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", output)]
    if len(ends) < len(starts):
        ends.append(duration)  # silence that lasts until the end
    return duration, list(zip(starts, ends))


def analyze(path):
    command = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
               "-af", "silencedetect=noise=-35dB:d=0.2", "-f", "null", "-"]
    result = subprocess.run(command, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", check=True)
    return parse_silences(result.stderr)


def speech_segments(duration, pauses):
    segments, current = [], 0.0
    for start, end in pauses:
        if start - current > 0.05:
            segments.append((current, start))
        current = max(current, end)
    if duration - current > 0.05:
        segments.append((current, duration))
    return segments


def times(blocks, duration, pauses, tolerance=1.5):
    """Returns (start, end) of each block.

    Ends of phrases or clauses snap to the nearest pause; the rest is split by
    text length, counting only the time with speech.
    """
    segments = speech_segments(duration, pauses)
    if not blocks or not segments:
        return []
    speech = sum(end - start for start, end in segments)

    # Position of each internal pause, measured in speech time.
    positions, accumulated = [], 0.0
    for start, end in segments[:-1]:
        accumulated += end - start
        positions.append(accumulated)

    weights = [len(block) for block in blocks]
    total = sum(weights)
    anchors, next_position, running_total = {0: 0.0, len(blocks): speech}, 0, 0
    for i, block in enumerate(blocks[:-1], 1):
        running_total += weights[i - 1]
        if not block.rstrip().endswith((".", "!", "?", "…", ",", ";", ":")):
            continue
        expected = speech * running_total / total
        candidates = [(abs(p - expected), j) for j, p in enumerate(positions)
                      if j >= next_position and abs(p - expected) <= tolerance]
        if candidates:
            _, j = min(candidates)
            anchors[i], next_position = positions[j], j + 1

    bounds = [0.0] * (len(blocks) + 1)
    marks = sorted(anchors)
    for a, b in zip(marks, marks[1:]):
        part, running_total = sum(weights[a:b]), 0
        for i in range(a, b + 1):
            bounds[i] = anchors[a] + (anchors[b] - anchors[a]) * running_total / part
            if i < b:
                running_total += weights[i]

    def to_audio_time(position, at_start):
        remaining = position
        for n, (start, end) in enumerate(segments):
            size = end - start
            on_edge = abs(remaining - size) < 1e-6
            if remaining < size - 1e-6 or (on_edge and not at_start) or n == len(segments) - 1:
                return start + min(remaining, size)
            remaining -= size

    return [(to_audio_time(bounds[i], True), to_audio_time(bounds[i + 1], False))
            for i in range(len(blocks))]
