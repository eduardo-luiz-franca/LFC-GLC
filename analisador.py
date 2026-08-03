"""Analisador sintatico descendente recursivo.

    E  -> ( E Op E )
    E  -> a
    Op -> + | - | * | /

Uma funcao por nao-terminal. A gramatica e' LL(1): o proximo caractere
ja' decide a producao, sem retrocesso.

Cada funcao registra a producao que aplicou antes de descer na recursao,
entao a lista final de producoes sai exatamente na ordem da derivacao
mais a esquerda.
"""

OPERADORES = "+-*/"

# Cada producao é (texto para exibir, lado direito da regra).
E_PARENTESES = ("E -> (E Op E)", ["(", "E", "Op", "E", ")"])
E_IDENT = ("E -> a", ["a"])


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
        self.producoes = []

    def analisar(self):
        """Analisa a cadeia e devolve as producoes aplicadas, em ordem."""
        self.pos = 0
        self.producoes = []

        self._E()
        sobra = self._atual()

        if sobra and sobra in OPERADORES:
            # A expressao antes do operador esta correta, mas a gramatica nao
            # tem E -> E Op E: toda operacao precisa dos parenteses.
            self._erro(
                f"encontrei '{sobra}' fora de parenteses; a gramatica so' gera "
                f"operacoes na forma (E Op E), como '(a+a)'"
            )
        if sobra:
            self._erro(f"sobra entrada apos a expressao: {self._nome()}")
        return self.producoes

    # E -> ( E Op E )  |  a
    def _E(self):
        caractere = self._atual()

        if caractere == "(":
            self.producoes.append(E_PARENTESES)
            self._consumir("(")
            self._E()
            self._Op()
            self._E()
            self._consumir(")")
            return

        if caractere == "a":
            self.producoes.append(E_IDENT)
            self._consumir("a")
            return

        self._erro(f"esperava '(' ou 'a', mas encontrei {self._nome()}")

    # Op -> + | - | * | /
    def _Op(self):
        caractere = self._atual()
        if not caractere or caractere not in OPERADORES:
            self._erro(f"esperava um operador (+, -, * ou /), mas encontrei {self._nome()}")
        self.producoes.append((f"Op -> {caractere}", [caractere]))
        self._consumir(caractere)

    # ------------------------------------------------------------------
    def _atual(self):
        """Proximo caractere significativo, ou '' no fim da entrada."""
        while self.pos < len(self.entrada) and self.entrada[self.pos].isspace():
            self.pos += 1
        return self.entrada[self.pos] if self.pos < len(self.entrada) else ""

    def _consumir(self, esperado):
        """Le o proximo caractere exigindo que ele seja `esperado`."""
        if self._atual() != esperado:
            self._erro(f"esperava '{esperado}', mas encontrei {self._nome()}")
        self.pos += 1

    def _nome(self):
        caractere = self._atual()
        return f"'{caractere}'" if caractere else "o fim da entrada"

    def _erro(self, mensagem):
        raise ErroSintatico(mensagem, self.entrada, min(self.pos, len(self.entrada)))
