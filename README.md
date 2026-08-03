# APS 2 — Análise Sintática de Expressões

Analisador sintático **descendente recursivo** para a Gramática Livre de Contexto:

```text
E  → ( E Op E )
E  → a
Op → + | − | * | /
```

Terminais: `( ) + - * / a` · Não-terminais: `E`, `Op` · Símbolo inicial: `E`

O programa lê uma expressão, decide se ela pertence à linguagem gerada pela
gramática e mostra a **sequência de derivação** (derivação mais à esquerda). Se
a cadeia tiver erro de sintaxe, mostra uma mensagem apontando a coluna do
problema. Python 3, sem dependências.

## Como executar

```bash
python main.py            # digite as expressões, uma por linha
python main.py "(a+a)"    # analisa a expressão passada como argumento
```

Uma sessão:

```text
$ python main.py
Gramatica:
    E  -> ( E Op E )
    E  -> a
    Op -> + | - | * | /

Digite uma expressao (ou 'sair' para terminar).

>>> (a*(a+a))

Entrada: '(a*(a+a))'
ACEITA. Derivacao mais a esquerda:

  0.    E
  1. => (E Op E)       [E -> (E Op E)]
  2. => (a Op E)       [E -> a]
  3. => (a*E)          [Op -> *]
  4. => (a*(E Op E))   [E -> (E Op E)]
  5. => (a*(a Op E))   [E -> a]
  6. => (a*(a+E))      [Op -> +]
  7. => (a*(a+a))      [E -> a]

>>> sair
```

## Arquivos

```text
main.py           leitura da entrada e impressão do resultado
analisador.py     o analisador descendente recursivo
derivacao.py      monta a derivação a partir das produções aplicadas
integrantes.txt   integrantes da equipe e link da apresentação
```

## Como funciona

### 1. O analisador (`analisador.py`)

Há **uma função para cada não-terminal**, como pede o enunciado:

- **`_E()`** lê o próximo caractere para decidir a produção:
  - `(` → aplica `E → (E Op E)`: consome o `(`, chama `_E()`, `_Op()`, `_E()` e
    por fim exige o `)`;
  - `a` → aplica `E → a` e retorna;
  - qualquer outro caractere → erro de sintaxe.
- **`_Op()`** exige exatamente um dos quatro operadores.

O estado do analisador é só a string de entrada e um índice `pos`. Três
auxiliares fazem o trabalho braçal: `_atual()` devolve o próximo caractere
significativo **sem consumi-lo** (o *lookahead*, pulando espaços), `_consumir(x)`
exige um caractere específico e avança, e `_erro()` lança a exceção guardando a
posição.

A gramática é **LL(1)**: os conjuntos *FIRST* das duas produções de `E` são
`{(}` e `{a}`, disjuntos, então um único caractere de *lookahead* decide a
produção — sem retrocesso (*backtracking*). Como não há recursão à esquerda,
cada chamada recursiva consome ao menos um terminal antes de se aprofundar, e a
análise sempre termina.

Depois de analisar o `E` inicial, `analisar()` exige que a entrada tenha
acabado. É isso que rejeita casos como `a+a` e `(a+a))`, em que existe uma
expressão válida no começo mas sobra entrada.

### 2. Da recursão para a derivação

Cada produção é guardada como uma dupla — o texto para exibir e o **lado
direito** da regra:

```python
E_PARENTESES = ("E -> (E Op E)", ["(", "E", "Op", "E", ")"])
E_IDENT      = ("E -> a",        ["a"])
```

O ponto central está em `_E()`: o registro da produção vem **antes** das
chamadas recursivas.

```python
if caractere == "(":
    self.producoes.append(E_PARENTESES)   # anota primeiro
    self._consumir("(")
    self._E()                             # só depois desce
    self._Op()
    self._E()
    self._consumir(")")
```

Como a recursão é em profundidade e da esquerda para a direita, o `E` da
esquerda é totalmente expandido antes de o `Op` e o `E` da direita serem
tocados — que é a definição de **derivação mais à esquerda**. A lista de
produções já sai na ordem certa, sem trabalho extra: a análise descendente
recursiva *é* uma derivação mais à esquerda sendo construída.

Para `(a+a)`, `analisar()` devolve:

```python
[("E -> (E Op E)", ["(", "E", "Op", "E", ")"]),
 ("E -> a",        ["a"]),
 ("Op -> +",       ["+"]),
 ("E -> a",        ["a"])]
```

### 3. A derivação (`derivacao.py`)

`derivar()` só reproduz esses passos. A forma sentencial é uma **lista de
símbolos** (para que `E` e `Op` sejam tratados como unidades), começando com
`["E"]`:

```python
forma = ["E"]
for producao, lado_direito in producoes:
    indice = _mais_a_esquerda(forma)            # acha o E ou Op mais à esquerda
    forma[indice:indice + 1] = lado_direito     # troca pelo lado direito
```

A atribuição em fatia remove o não-terminal e coloca os símbolos do lado direito
no lugar — é literalmente "aplicar a produção". O passo a passo de `(a+a)`:

| # | Produção | Trocou | `forma` | Exibido |
| --- | --- | --- | --- | --- |
| 0 | — | — | `["E"]` | `E` |
| 1 | `E → (E Op E)` | `E` (índice 0) | `["(", "E", "Op", "E", ")"]` | `(E Op E)` |
| 2 | `E → a` | `E` (índice 1) | `["(", "a", "Op", "E", ")"]` | `(a Op E)` |
| 3 | `Op → +` | `Op` (índice 2) | `["(", "a", "+", "E", ")"]` | `(a+E)` |
| 4 | `E → a` | `E` (índice 3) | `["(", "a", "+", "a", ")"]` | `(a+a)` |

Quando as produções acabam não sobra nenhum não-terminal, e a forma sentencial
é exatamente a cadeia de entrada.

Num caso aninhado como `((a+a)*a)`, as duas primeiras produções são
`E → (E Op E)` seguidas, então o não-terminal mais à esquerda passa a estar
**dentro** do parêntese interno — e o `Op` de fora só é resolvido depois que
todo o `(a+a)` já virou terminal:

```text
  0.    E
  1. => (E Op E)          [E -> (E Op E)]
  2. => ((E Op E) Op E)   [E -> (E Op E)]
  3. => ((a Op E) Op E)   [E -> a]
  4. => ((a+E) Op E)      [Op -> +]
  5. => ((a+a) Op E)      [E -> a]
  6. => ((a+a)*E)         [Op -> *]
  7. => ((a+a)*a)         [E -> a]
```

Por fim, `_texto()` junta os símbolos numa string colocando espaço só onde é
preciso (`E Op E` precisa, `(a+a)` não), e `formatar()` alinha a coluna das
regras pela maior forma sentencial.

### 4. Os erros

`ErroSintatico` guarda a mensagem, a cadeia e a posição, e sabe se formatar com
um `^` sob o ponto do problema. Cada tipo de erro cai numa verificação
diferente:

| Entrada | Onde é detectado |
| --- | --- |
| `(b+a)` | `_E()` — nenhuma produção de `E` começa com `b` |
| `(a a)` | `_Op()` — o caractere não é `+ - * /` |
| `(a+a` | `_consumir(')')` — a produção exige o parêntese de fechamento |
| `a+a`, `(a+a)*a` | `analisar()` — sobrou um operador: falta o parêntese em volta da operação |
| `aa`, `(a+a))` | `analisar()` — a expressão terminou mas sobrou entrada |

```text
Entrada: '(a a)'
REJEITADA: a cadeia nao pertence a linguagem.

Erro sintatico (coluna 4): esperava um operador (+, -, * ou /), mas encontrei 'a'
  (a a)
     ^
```

## Casos testados

Aceitas: `a`, `(a+a)`, `(a-a)`, `(a*a)`, `(a/a)`, `(a * (a + a))`,
`((a+a)/(a*a))`. Espaços em branco são ignorados, então `(a + a)` e `(a+a)` são
equivalentes.

Rejeitadas: cadeia vazia, `(`, `a+a` (a gramática exige parênteses em toda
operação), `(a+a`, `(a+)`, `(a a)`, `(a++a)`, `(a+a))`, `aa`, `(b+a)`
(caractere fora do alfabeto), `(a+a+a)` (só dois operandos por par de
parênteses).
