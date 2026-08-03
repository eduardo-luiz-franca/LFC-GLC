"""APS 2 - Analise Sintatica de Expressoes.

    E  -> ( E Op E )
    E  -> a
    Op -> + | - | * | /

Uso:
    python main.py            # digite as expressoes, uma por linha
    python main.py "(a+a)"    # analisa a expressao passada como argumento
"""

import sys

from analisador import Analisador, ErroSintatico
from arvore import desenhar

GRAMATICA = """Gramatica:
    E  -> ( E Op E )
    E  -> a
    Op -> + | - | * | /"""


def analisar_e_exibir(expressao):
    """Analisa a expressao e mostra a arvore sintatica ou o erro."""
    print(f"\nEntrada: {expressao!r}")
    try:
        raiz = Analisador(expressao).analisar()
    except ErroSintatico as erro:
        print("REJEITADA: a cadeia nao pertence a linguagem.\n")
        print(erro.formatar())
        return

    print("ACEITA. Arvore sintatica:\n")
    print(desenhar(raiz))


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
