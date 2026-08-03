# APS 2 — Análise Sintática de Expressões

Analisador sintático **descendente recursivo** para a Gramática Livre de Contexto:

```text
E  → ( E Op E )
E  → a
Op → + | − | * | /
```

Terminais: `( ) + - * / a` · Não-terminais: `E`, `Op` · Símbolo inicial: `E`

O programa lê uma expressão, decide se ela pertence à linguagem e mostra a
**sequência de derivação** (derivação mais à esquerda); se houver erro de
sintaxe, mostra a mensagem apontando a coluna do problema. Python 3, sem
dependências.

## Como executar

```bash
python main.py            # digite as expressões, uma por linha
python main.py "(a+a)"    # analisa a expressão passada como argumento
```

## Arquivos

```text
main.py           leitura da entrada e impressão do resultado
analisador.py     o analisador descendente recursivo
derivacao.py      monta a derivação a partir das produções aplicadas
integrantes.txt   integrantes da equipe e link da apresentação
```

## Como funciona

### O analisador

Há **uma função para cada não-terminal**, como pede o enunciado:

- `_E()` olha o próximo caractere para escolher a produção: se for `(`, aplica
  `E → (E Op E)` — consome o `(`, chama `_E()`, `_Op()`, `_E()` e por fim exige
  o `)`; se for `a`, aplica `E → a` e retorna. Qualquer outro caractere é erro.
- `_Op()` exige exatamente um dos quatro operadores.

A gramática é **LL(1)**: os conjuntos *FIRST* das duas produções de `E` são
`{(}` e `{a}`, disjuntos, então um único caractere de *lookahead* decide a
produção — sem retrocesso. Como não há recursão à esquerda, cada chamada
recursiva consome ao menos um terminal e a análise sempre termina.

Depois de analisar o `E` inicial, o programa exige que a entrada tenha acabado
— é isso que rejeita casos como `(a+a))` ou `a+a`, em que existe uma expressão
válida mas sobra entrada. Espaços em branco são ignorados, então `(a + a)` e
`(a+a)` são equivalentes.

### A derivação

Cada função registra a produção que aplicou **antes** de descer na recursão, o
que faz a lista de produções sair exatamente na ordem da **derivação mais à
esquerda** — a análise descendente recursiva é, na prática, essa derivação
sendo construída.

`derivacao.py` só reproduz os passos: começa com a forma sentencial `["E"]` e,
para cada produção da lista, substitui o não-terminal mais à esquerda pelo lado
direito da regra, até sobrarem apenas terminais.

Saída para `(a*(a+a))`:

```text
  0.    E
  1. => (E Op E)       [E -> (E Op E)]
  2. => (a Op E)       [E -> a]
  3. => (a*E)          [Op -> *]
  4. => (a*(E Op E))   [E -> (E Op E)]
  5. => (a*(a Op E))   [E -> a]
  6. => (a*(a+E))      [Op -> +]
  7. => (a*(a+a))      [E -> a]
```

E para `(a a)`:

```text
Erro sintatico (coluna 4): esperava um operador (+, -, * ou /), mas encontrei 'a'
  (a a)
     ^
```

## Casos testados

Aceitas: `a`, `(a+a)`, `(a-a)`, `(a*a)`, `(a/a)`, `(a * (a + a))`,
`((a+a)/(a*a))`.

Rejeitadas: cadeia vazia, `(`, `a+a` (a gramática exige parênteses em toda
operação), `(a+a`, `(a+)`, `(a a)`, `(a++a)`, `(a+a))`, `aa`, `(b+a)`
(caractere fora do alfabeto), `(a+a+a)` (só dois operandos por par de
parênteses).
