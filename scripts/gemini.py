"""What the skill needs to generate voices with Google Gemini."""
import base64
import json
import urllib.request

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
KEY_VARIABLE = "GEMINI_API_KEY"
# "lite" has its own quota: useful when the first one runs out.
MODELS = {"flash": "gemini-3.8-flash-tts", "lite": "gemini-3.8-flash-lite-tts"}
VOICES = {
    "Puck": ("male", "cheerful"),
    "Charon": ("male", "informative"),
    "Achird": ("male", "friendly"),
    "Iapetus": ("male", "clear"),
    "Sulafat": ("female", "warm"),
    "Kore": ("female", "firme"),
    "Leda": ("female", "young"),
    "Laomedeia": ("female", "cheerful"),
}
NOTICE = ("The text goes to Google and uses one of the day's recordings. In the free tier, Google "
          "uses the texts and audio to improve its products.")


def build_request(text, voice, key, model="flash", style=None):
    speech = {"type": "text", "text": text}
    if style:    # kept apart from the text, so it is not read aloud
        speech["annotations"] = [{"type": "speech_metadata", "style": style}]
    body = {"model": MODELS[model],
            "input": [{"type": "user_input", "content": [speech]}],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice}]}}
    return urllib.request.Request(
        URL, json.dumps(body).encode(),
        {"Content-Type": "application/json", "x-goog-api-key": key}, method="POST")


def extract_audio(response):
    """The audio (WAV) comes as base64, in the last audio block of the response."""
    blocks = [block for step in json.loads(response).get("steps", [])
              for block in step.get("content") or []
              if block.get("type") == "audio" and block.get("data")]
    if not blocks:
        raise ValueError("Gemini answered without audio")
    return base64.b64decode(blocks[-1]["data"])


def explain_error(code):
    if code == 429:
        return ("The free Gemini limit has run out for now. Try the other model with "
                "--gemini-model lite, or wait until tomorrow.")
    if code in (400, 401, 403):
        return (f"Gemini refused the request (HTTP {code}). Check the key in {KEY_VARIABLE} and the "
                "voice name.")
    return f"Gemini could not generate the audio (HTTP {code}). Try again in a little while."
