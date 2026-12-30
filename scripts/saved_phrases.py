"""Guarda as frases de uma narração, para refazer só as que precisarem."""
import json
import shutil
from pathlib import Path

INDICE = "narration.json"
# Nomes usados até dezembro de 2026: as narrações antigas continuam abrindo.
INDICE_ANTIGO = "narracao.json"
RITMOS_ANTIGOS = {"lento": "slow", "rapido": "fast"}


def pasta_de(narracao):
    """A pasta de frases que acompanha uma narração (ou a própria pasta)."""
    narracao = Path(narracao)
    return narracao if narracao.is_dir() else narracao.with_name(f"{narracao.stem}-phrases")


def abrir(narracao):
    """Devolve a pasta e os dados guardados."""
    pasta = pasta_de(narracao)
    if not pasta.is_dir():
        pasta = pasta.with_name(f"{Path(narracao).stem}-frases")
    indice = pasta / INDICE
    if not indice.is_file():
        indice = pasta / INDICE_ANTIGO
    dados = json.loads(indice.read_text(encoding="utf-8"))
    dados["ritmo"] = RITMOS_ANTIGOS.get(dados.get("ritmo"), dados.get("ritmo", "normal"))
    for frase in dados["frases"].values():
        if "versoes" not in frase:    # narrações antigas guardavam só a escolhida
            frase["versoes"] = [{"arquivo": frase["arquivo"], "problemas": frase["problemas"]}]
            frase["escolhida"] = 1
    return pasta, dados


class Guardadas:
    """Salva a cada frase pronta, para nada se perder se algo falhar no meio."""

    def __init__(self, pasta, voz, genero, idioma, amostra=None, ritmo="normal",
                 motor="voicestudio"):
        self.pasta = Path(pasta)
        self.pasta.mkdir(parents=True)
        self.dados = {"motor": motor, "voz": voz, "genero": genero, "idioma": idioma, "ritmo": ritmo,
                      "amostra": None, "texto_amostra": None, "completa": False, "frases": {}}
        if amostra:
            nome = f"sample{Path(amostra[0]).suffix}"
            shutil.copyfile(amostra[0], self.pasta / nome)
            self.dados.update(amostra=nome, texto_amostra=amostra[1])
        self.salvar()

    def salvar(self):
        (self.pasta / INDICE).write_text(
            json.dumps(self.dados, ensure_ascii=False, indent=2), encoding="utf-8")

    def guardar(self, numero, frase, falada, versoes, escolhida, semente, copiar=shutil.copyfile):
        """`versoes` traz pares (arquivo, problemas); `escolhida` conta a partir de 1."""
        guardadas = []
        for vez, (arquivo, problemas) in enumerate(versoes, 1):
            nome = f"{numero:02d}-{vez}.wav"
            copiar(arquivo, self.pasta / nome)
            guardadas.append({"arquivo": nome, "problemas": problemas})
        self.dados["frases"][str(numero)] = {
            "frase": frase, "falada": falada, "versoes": guardadas,
            "escolhida": escolhida, "semente": semente}
        self.salvar()

    def concluir(self):
        """Marca que o áudio final saiu; sem isso, dá para continuar de onde parou."""
        self.dados["completa"] = True
        self.salvar()

    def arquivos(self):
        """Os arquivos escolhidos, na ordem do roteiro."""
        frases = self.dados["frases"]
        return [self.pasta / f["versoes"][f["escolhida"] - 1]["arquivo"]
                for _, f in sorted(frases.items(), key=lambda par: int(par[0]))]


def escolher(frases, escolhas):
    """Troca a versão usada em cada frase. `escolhas` traz textos como "2:3"."""
    for escolha in escolhas:
        numero, _, versao = escolha.partition(":")
        if numero not in frases:
            raise ValueError(f"there is no phrase {numero or '?'} in this narration")
        total = len(frases[numero]["versoes"])
        if not (versao.isdecimal() and 1 <= int(versao) <= total):
            raise ValueError(f"phrase {numero} has {total} versions; use, for example, {numero}:1")
        frases[numero]["escolhida"] = int(versao)


def separar(itens, guardadas, refazer=()):
    """Divide os itens (número, frase, falada) entre reaproveitados e pendentes.

    Uma frase só é reaproveitada se a fala não mudou, mesmo que tenha trocado de lugar.
    Os pendentes levam a última semente usada, para a nova versão sair diferente.
    """
    por_fala = {}
    for dados in guardadas.values():
        por_fala.setdefault(dados["falada"], []).append(dados)
    prontos, pendentes = [], []
    for item in itens:
        iguais = por_fala.get(item[2])
        dados = iguais.pop(0) if iguais else None
        if dados and item[0] not in refazer:
            prontos.append((item, dados))
        else:
            pendentes.append((item, dados["semente"] if dados else 0))
    return prontos, pendentes
