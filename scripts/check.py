"""Measures the defects of a narration based on what was heard in it.

Each word heard is a tuple (text, start, end, confidence).
"""
import difflib
import re
import unicodedata

MID_PAUSE = 0.45    # seconds without punctuation: it stuttered
LONG_PAUSE = 0.9       # seconds, even with punctuation: it took too long
SLOW_PACE = 3.6       # syllables per second of speech
FAST_PACE = 7.0
TOLERATED_ERROR = 0.08    # share of the text that the transcription may get wrong
MIN_CONFIDENCE = 0.35


# From 0 to 20: the transcription often turns these numbers into digits.
NUMBERS = {
    "pt": "zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze "
          "quinze dezesseis dezessete dezoito dezenove vinte",
    "en": "zero one two three four five six seven eight nine ten eleven twelve thirteen "
          "fourteen fifteen sixteen seventeen eighteen nineteen twenty",
    "es": "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce "
          "quince dieciséis diecisiete dieciocho diecinueve veinte",
    "fr": "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze "
          "quinze seize dix-sept dix-huit dix-neuf vingt",
    "it": "zero uno due tre quattro cinque sei sette otto nove dieci undici dodici tredici "
          "quattordici quindici sedici diciassette diciotto diciannove venti",
}
PORTUGUESE_TENS = "vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()


def spell_out(number, language="pt"):
    """Up to 20 in every language and up to 99 in Portuguese; the rest stays in digits."""
    n = int(number)
    names = NUMBERS[language].split()
    if n <= 20:
        return names[n]
    if language == "pt" and n < 100:
        return PORTUGUESE_TENS[n // 10 - 2] + (" e " + names[n % 10] if n % 10 else "")
    return number


def strip_accents(text):
    text = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def spell_out_numbers(text, language):
    return re.sub(r"\d+", lambda m: spell_out(m.group(0), language), text)


def sound(text, language="pt"):
    """Only the letters, without accents or repetitions: matches spellings that sound alike."""
    text = spell_out_numbers(text, language)
    letters = "".join(c for c in strip_accents(text) if c.isalnum())
    return re.sub(r"(\D)\1", r"\1", letters)


def syllables(text, language="pt"):
    text = strip_accents(spell_out_numbers(text, language))
    # Each remaining digit (large numbers) is worth about two syllables.
    return len(re.findall(r"[aeiouy]+", text)) + 2 * len(re.findall(r"\d", text))


def error_rate(expected, heard, language="pt"):
    a, b = sound(expected, language), sound(heard, language)
    return 1 - difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def evaluate(text, words, spoken=None, language="pt", hard=()):
    """Returns (score, problems). A score of 0 is the best possible.

    `spoken` is the text with the pronunciation dictionary applied. Between it and the
    original, the one closest to what was heard counts. `hard` has the words that the
    voice may mispronounce: each one must be recognized.
    """
    if not words:
        return -100.0, ["no speech was heard"]
    problems, score = [], 0.0

    heard = " ".join(p[0].strip() for p in words)
    error = min(error_rate(t, heard, language) for t in (text, spoken or text))
    if error > TOLERATED_ERROR:
        problems.append(f'pronunciation: heard "{heard}"')
    score -= 14 * error

    for word in hard:
        if sound(word, language) not in sound(heard, language):
            problems.append(f'hard word: "{word}" was not recognized')
            score -= 0.5

    # The transcription adds "?" based on intonation and words: it is a hint, not a certainty.
    questions, heard_questions = (len(re.findall(r"\?+", t)) for t in (text, heard))
    if heard_questions < questions:
        problems.append("question: it may sound like a statement")
        score -= 0.5

    paused = 0.0
    for current, following in zip(words, words[1:]):
        pause = following[1] - current[2]
        if pause < 0.12:
            continue
        paused += pause
        punctuated = current[0].rstrip().endswith((".", ",", "!", "?", ":", ";", "…"))
        limit = LONG_PAUSE if punctuated else MID_PAUSE
        if pause > limit:
            kind = "long pause" if punctuated else "stutter"
            problems.append(f'{kind}: {pause:.1f}s after "{current[0].strip()}"')
            score -= 1 + (pause - limit)

    speaking_time = max(0.2, words[-1][2] - words[0][1] - paused)
    syllable_count = syllables(text, language)
    pace = syllable_count / speaking_time
    if syllable_count >= 6:    # the measure is not reliable for very short phrases
        if pace < SLOW_PACE:
            problems.append(f"dragging speech ({pace:.1f} syllables/s)")
            score -= SLOW_PACE - pace
        elif pace > FAST_PACE:
            problems.append(f"rushed speech ({pace:.1f} syllables/s)")
            score -= pace - FAST_PACE

    # If a dictionary word was heard with its correct spelling, the pronunciation worked:
    # names and foreign terms tend to have low confidence even so.
    understood = ({sound(p, language) for p in text.split()}
                  - {sound(p, language) for p in (spoken or text).split()})
    unclear = [p[0].strip() for p in words
               if p[3] < MIN_CONFIDENCE and sound(p[0], language) not in understood]
    if unclear:
        problems.append("unclear word: " + ", ".join(unclear))
        score -= 0.3 * len(unclear)
    return round(score, 2), problems
