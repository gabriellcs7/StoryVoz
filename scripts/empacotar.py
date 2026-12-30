"""Monta o storyvoz.zip, a versão leve para as IAs usadas no navegador.

Elas não gravam a narração e algumas recusam arquivos de áudio. Por isso, vão só os
guias e os scripts que funcionam sem internet e sem instalar nada.
"""
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPTS = ("conferir.py", "en.json", "estimar_duracao.py", "gerar_legendas.py", "lingua.py",
           "roteiro.py", "sincronizar.py")


def conteudo():
    """Caminho dentro do pacote -> arquivo de origem."""
    arquivos = [RAIZ / "SKILL.md", *sorted((RAIZ / "references").rglob("*.md")),
                *(RAIZ / "scripts" / nome for nome in SCRIPTS)]
    itens = {arquivo.relative_to(RAIZ).as_posix(): arquivo for arquivo in arquivos}
    itens["LICENSE.txt"] = RAIZ / "LICENSE"    # sem extensão, pode ser recusado
    return itens


def empacotar(destino):
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as pacote:
        for nome, origem in conteudo().items():
            # A pasta precisa ter o mesmo nome da skill.
            pacote.write(origem, f"storyvoz/{nome}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    destino = Path(sys.argv[1] if len(sys.argv) > 1 else "storyvoz.zip")
    empacotar(destino)
    print(f"Pacote salvo em {destino} ({destino.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
