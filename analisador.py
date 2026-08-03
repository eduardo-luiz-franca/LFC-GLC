"""Analisador sintatico descendente recursivo.

    E  -> ( E Op E )
    E  -> a
    Op -> + | - | * | /

Uma funcao por nao-terminal. A gramatica e' LL(1): o proximo caractere
ja' decide a producao, sem retrocesso.
"""

from arvore import No

OPERADORES = "+-*/"


class ErroSintatico(Exception):
    """Cadeia que nao segue as regras da gramatica."""

    def __init__(self, mensagem, entrada, posicao):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.entrada = entrada
        self.posicao = posicao

    def formatar(self):
        """Mensagem em 3 linhas, com um '^' sob o ponto do problema."""
        return (
            f"Erro sintatico (coluna {self.posicao + 1}): {self.mensagem}\n"
            f"  {self.entrada}\n"
            f"  {' ' * self.posicao}^"
        )


class Analisador:
    def __init__(self, entrada):
        self.entrada = entrada
        self.pos = 0

    def analisar(self):
        """Analisa a cadeia inteira e devolve a raiz da arvore sintatica."""
        raiz = self._E()
        if self._atual():
            self._erro(f"sobra entrada apos a expressao: {self._nome()}")
        return raiz

    # E -> ( E Op E )  |  a
    def _E(self):
        caractere = self._atual()

        if caractere == "(":
            filhos = [
                self._consumir("("),
                self._E(),
                self._Op(),
                self._E(),
                self._consumir(")"),
            ]
            return No("E", filhos, "E -> (E Op E)")

        if caractere == "a":
            return No("E", [self._consumir("a")], "E -> a")

        self._erro(f"esperava '(' ou 'a', mas encontrei {self._nome()}")

    # Op -> + | - | * | /
    def _Op(self):
        caractere = self._atual()
        if not caractere or caractere not in OPERADORES:
            self._erro(f"esperava um operador (+, -, * ou /), mas encontrei {self._nome()}")
        return No("Op", [self._consumir(caractere)], f"Op -> {caractere}")

    # ------------------------------------------------------------------
    def _atual(self):
        """Proximo caractere significativo, ou '' no fim da entrada."""
        while self.pos < len(self.entrada) and self.entrada[self.pos].isspace():
            self.pos += 1
        return self.entrada[self.pos] if self.pos < len(self.entrada) else ""

    def _consumir(self, esperado):
        """Le o proximo caractere exigindo que seja `esperado`; devolve a folha."""
        if self._atual() != esperado:
            self._erro(f"esperava '{esperado}', mas encontrei {self._nome()}")
        self.pos += 1
        return No(esperado)

    def _nome(self):
        caractere = self._atual()
        return f"'{caractere}'" if caractere else "o fim da entrada"

    def _erro(self, mensagem):
        raise ErroSintatico(mensagem, self.entrada, min(self.pos, len(self.entrada)))
