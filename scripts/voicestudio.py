"""O que os scripts têm em comum ao usar o Voice Studio."""
import sys
import urllib.request
import uuid

BASE = "http://127.0.0.1:3900"
SEM_RESPOSTA = "Voice Studio did not respond. Open the program and try again."
PERGUNTA = (
    "Do you really want to use Voice Studio? It can take up a lot of space on your computer (5 to "
    "10 GB), and it takes a little while to generate the voices."
)


def montar_formulario(campos, arquivo):
    limite = uuid.uuid4().hex
    partes = [
        f'--{limite}\r\nContent-Disposition: form-data; name="{chave}"\r\n\r\n{valor}\r\n'.encode()
        for chave, valor in campos.items()
    ]
    nome = "gravacao" + arquivo.suffix.lower()
    partes.append(
        f'--{limite}\r\nContent-Disposition: form-data; name="ref_audio"; filename="{nome}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n".encode()
        + arquivo.read_bytes() + b"\r\n"
    )
    partes.append(f"--{limite}--\r\n".encode())
    return b"".join(partes), {"Content-Type": f"multipart/form-data; boundary={limite}"}


def adicionar_confirmacao(parser, ajuda="the person has already said they want to use Voice Studio"):
    parser.add_argument("--confirm", action="store_true", help=ajuda)


def esta_aberto():
    try:
        with urllib.request.urlopen(f"{BASE}/health", timeout=5):
            return True
    except OSError:
        return False


def exigir_confirmacao(confirmado):
    """Trava de segurança: a pergunta não pode ser pulada por esquecimento."""
    if not confirmado:
        sys.exit(f"{PERGUNTA}\nIf the person says yes, run it again with --confirm.")
