"""O que os scripts têm em comum ao usar o Voice Studio."""
import sys
import urllib.request
import uuid

from lingua import tr

BASE = "http://127.0.0.1:3900"
SEM_RESPOSTA = tr("O Voice Studio não respondeu. Abra o programa e tente de novo.")
PERGUNTA = (
    tr("Você quer mesmo usar o Voice Studio? Ele pode preencher um bom espaço no "
       "seu computador (de 5 a 10 GB) e demora um pouco para gerar as vozes.")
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


def adicionar_confirmacao(parser, ajuda=tr("a pessoa já respondeu que quer usar o Voice Studio")):
    parser.add_argument("--confirmar", action="store_true", help=ajuda)


def esta_aberto():
    try:
        with urllib.request.urlopen(f"{BASE}/health", timeout=5):
            return True
    except OSError:
        return False


def exigir_confirmacao(confirmado):
    """Trava de segurança: a pergunta não pode ser pulada por esquecimento."""
    if not confirmado:
        sys.exit(tr("{PERGUNTA}\nSe a pessoa disser que sim, rode de novo com --confirmar.",
                    PERGUNTA=PERGUNTA))
