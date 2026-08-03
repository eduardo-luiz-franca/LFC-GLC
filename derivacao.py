"""Monta a derivacao mais a esquerda a partir das producoes aplicadas.

Comeca-se com o simbolo inicial E e, a cada passo, o nao-terminal mais a
esquerda e' substituido pelo lado direito da proxima producao:

    E => (E Op E) => (a Op E) => (a+E) => (a+a)
"""

NAO_TERMINAIS = ("E", "Op")


def derivar(producoes):
    """Devolve a lista de passos [(forma sentencial, producao aplicada), ...]."""
    forma = ["E"]
    passos = [(_texto(forma), None)]

    for producao, lado_direito in producoes:
        indice = _mais_a_esquerda(forma)
        forma[indice:indice + 1] = lado_direito   # aplica a producao
        passos.append((_texto(forma), producao))

    return passos


def formatar(passos):
    """Formata a derivacao em linhas numeradas, com as producoes alinhadas."""
    largura = max(len(forma) for forma, _ in passos)
    linhas = []
    for numero, (forma, producao) in enumerate(passos):
        seta = "  " if numero == 0 else "=>"
        regra = f"   [{producao}]" if producao else ""
        linhas.append(f"{numero:>3}. {seta} {forma:<{largura}}{regra}".rstrip())
    return "\n".join(linhas)


def _mais_a_esquerda(forma):
    """Indice do nao-terminal mais a esquerda da forma sentencial."""
    for indice, simbolo in enumerate(forma):
        if simbolo in NAO_TERMINAIS:
            return indice
    return None


def _texto(forma):
    """Escreve a forma sentencial, separando so' o que precisa de espaco.

    'E Op E' precisa dos espacos para nao virar 'EOpE', mas os terminais
    ficam colados, iguais a' cadeia de entrada: '(a+a)'.
    """
    texto = ""
    for simbolo in forma:
        if texto and _separa(texto[-1], simbolo[0]):
            texto += " "
        texto += simbolo
    return texto


def _separa(anterior, atual):
    """So' os nao-terminais (E, Op) pedem espaco: 'E Op E', ') Op', 'Op ('."""
    return (anterior.isalnum() or anterior == ")") and (atual.isalnum() or atual == "(")
