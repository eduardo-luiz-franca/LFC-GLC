"""Arvore sintatica: um no por simbolo da gramatica."""


class No:
    """Um no da arvore.

    Nos internos guardam um nao-terminal (E ou Op) e a producao aplicada;
    as folhas guardam um terminal lido da entrada.
    """

    def __init__(self, simbolo, filhos=(), producao=None):
        self.simbolo = simbolo
        self.filhos = list(filhos)
        self.producao = producao


def desenhar(no, prefixo="", conector=""):
    """Devolve a arvore desenhada em varias linhas, no estilo do `tree`."""
    rotulo = no.simbolo if no.filhos else f"'{no.simbolo}'"
    linha = prefixo + conector + rotulo
    if no.producao:
        linha = f"{linha:<28}[{no.producao}]"

    linhas = [linha]
    if conector:
        prefixo += "    " if conector.startswith("└") else "│   "

    for i, filho in enumerate(no.filhos):
        ultimo = i == len(no.filhos) - 1
        linhas.append(desenhar(filho, prefixo, "└── " if ultimo else "├── "))

    return "\n".join(linhas)
