"""What the scripts have in common when using Voice Studio."""
import sys
import urllib.request
import uuid

BASE = "http://127.0.0.1:3900"
NO_RESPONSE = "Voice Studio did not respond. Open the program and try again."
QUESTION = (
    "Do you really want to use Voice Studio? It can take up a lot of space on your computer (5 to "
    "10 GB), and it takes a little while to generate the voices."
)


def build_form(fields, file):
    boundary = uuid.uuid4().hex
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode()
        for key, value in fields.items()
    ]
    name = "recording" + file.suffix.lower()
    parts.append(
        f'--{boundary}\r\nContent-Disposition: form-data; name="ref_audio"; filename="{name}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n".encode()
        + file.read_bytes() + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), {"Content-Type": f"multipart/form-data; boundary={boundary}"}


def add_confirmation(parser, help_text="the person has already said they want to use Voice Studio"):
    parser.add_argument("--confirm", action="store_true", help=help_text)


def is_open():
    try:
        with urllib.request.urlopen(f"{BASE}/health", timeout=5):
            return True
    except OSError:
        return False


def require_confirmation(confirmed):
    """Safety lock: the question can't be skipped by accident."""
    if not confirmed:
        sys.exit(f"{QUESTION}\nIf the person says yes, run it again with --confirm.")
