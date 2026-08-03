"""APS 2 - Analise Sintatica de Expressoes.

    E  -> ( E Op E )
    E  -> a
    Op -> + | - | * | /

Uso:
    python main.py            # digite as expressoes, uma por linha
    python main.py "(a+a)"    # analisa a expressao passada como argumento
"""

import sys

import derivacao
from analisador import Analisador, ErroSintatico

GRAMATICA = """Gramatica:
    E  -> ( E Op E )
    E  -> a
    Op -> + | - | * | /"""


def analisar_e_exibir(expressao):
    """Analisa a expressao e mostra a derivacao ou o erro de sintaxe."""
    print(f"\nEntrada: {expressao!r}")
    try:
        producoes = Analisador(expressao).analisar()
    except ErroSintatico as erro:
        print("REJEITADA: a cadeia nao pertence a linguagem.\n")
        print(erro.formatar())
        return

    print("ACEITA. Derivacao mais a esquerda:\n")
    print(derivacao.formatar(derivacao.derivar(producoes)))


def main():
    if len(sys.argv) > 1:
        for expressao in sys.argv[1:]:
            analisar_e_exibir(expressao)
        return

    print(GRAMATICA)
    print("\nDigite uma expressao (ou 'sair' para terminar).")
    while True:
        try:
            expressao = input("\n>>> ")
        except EOFError:
            break
        if expressao.strip().lower() == "sair":
            break
        if expressao.strip():
            analisar_e_exibir(expressao)


if __name__ == "__main__":
    main()
