"""O que a skill precisa para gerar voz com o Google Gemini."""
import base64
import json
import urllib.request

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
CHAVE = "GEMINI_API_KEY"
# O "lite" tem uma cota própria: serve quando a do primeiro acaba.
MODELOS = {"flash": "gemini-3.8-flash-tts", "lite": "gemini-3.8-flash-lite-tts"}
VOZES = {
    "Puck": ("masculina", "animada"),
    "Charon": ("masculina", "informativa"),
    "Achird": ("masculina", "amigável"),
    "Iapetus": ("masculina", "clara"),
    "Sulafat": ("feminina", "calorosa"),
    "Kore": ("feminina", "firme"),
    "Leda": ("feminina", "jovem"),
    "Laomedeia": ("feminina", "animada"),
}
AVISO = ("The text goes to Google and uses one of the day's recordings. In the free tier, Google "
         "uses the texts and audio to improve its products.")


def montar_pedido(texto, voz, chave, modelo="flash", estilo=None):
    fala = {"type": "text", "text": texto}
    if estilo:    # vai separado do texto, para não ser lido em voz alta
        fala["annotations"] = [{"type": "speech_metadata", "style": estilo}]
    corpo = {"model": MODELOS[modelo],
             "input": [{"type": "user_input", "content": [fala]}],
             "response_format": {"type": "audio"},
             "generation_config": {"speech_config": [{"voice": voz}]}}
    return urllib.request.Request(
        URL, json.dumps(corpo).encode(),
        {"Content-Type": "application/json", "x-goog-api-key": chave}, method="POST")


def extrair_audio(resposta):
    """O áudio (WAV) vem em base64, no último bloco de áudio da resposta."""
    blocos = [bloco for etapa in json.loads(resposta).get("steps", [])
              for bloco in etapa.get("content") or []
              if bloco.get("type") == "audio" and bloco.get("data")]
    if not blocos:
        raise ValueError("Gemini answered without audio")
    return base64.b64decode(blocos[-1]["data"])


def explicar_erro(codigo):
    if codigo == 429:
        return ("The free Gemini limit has run out for now. Try the other model with "
                "--gemini-model lite, or wait until tomorrow.")
    if codigo in (400, 401, 403):
        return (f"Gemini refused the request (HTTP {codigo}). Check the key in {CHAVE} and the "
                "voice name.")
    return f"Gemini could not generate the audio (HTTP {codigo}). Try again in a little while."
