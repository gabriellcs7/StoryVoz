"""O que a skill precisa para gerar voz com o Google Gemini."""
import base64
import json
import urllib.request

from lingua import tr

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
AVISO = (tr("O texto vai para o Google e gasta uma das gravações do dia. No uso "
            "gratuito, o Google usa os textos e os áudios para melhorar os produtos "
            "dele."))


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
        raise ValueError(tr("o Gemini respondeu sem áudio"))
    return base64.b64decode(blocos[-1]["data"])


def explicar_erro(codigo):
    if codigo == 429:
        return (tr("O limite gratuito do Gemini acabou por agora. Tente o outro modelo com "
                   "--modelo-gemini lite, ou espere até amanhã."))
    if codigo in (400, 401, 403):
        return (tr("O Gemini recusou o pedido (HTTP {codigo}). Confira a chave em {CHAVE} e o "
                   "nome da voz.", codigo=codigo, CHAVE=CHAVE))
    return tr("O Gemini não conseguiu gerar o áudio (HTTP {codigo}). Tente de novo daqui "
              "a pouco.", codigo=codigo)
