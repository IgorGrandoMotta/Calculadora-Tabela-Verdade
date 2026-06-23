"""
Calculadora de Tabela Verdade
Suporta: negação (~), and (^), or (V), implicação (->), bicondicional (<->)
"""

import re
import itertools


def extrair_variaveis(sentenca):
    """Extrai as variáveis da sentença em ordem de aparição."""
    # Encontra todas as letras isoladas (variáveis)
    variaveis = []
    for token in re.findall(r'[a-zA-Z]+', sentenca):
        if token.lower() != 'v' and token not in variaveis:
            variaveis.append(token)
    return variaveis


def tokenizar(sentenca):
    """Transforma a sentença em tokens."""
    tokens = []
    i = 0
    while i < len(sentenca):
        c = sentenca[i]

        if c == ' ':
            i += 1
            continue

        # Bicondicional <->
        if sentenca[i:i+3] == '<->':
            tokens.append('<->')
            i += 3
            continue

        # Implicação ->
        if sentenca[i:i+2] == '->':
            tokens.append('->')
            i += 2
            continue

        # Operadores e parênteses
        if c in ('~', '^', '(', ')'):
            tokens.append(c)
            i += 1
            continue

        # "V" maiúsculo isolado = OR
        if (c == 'V'or c == 'v') and (i + 1 >= len(sentenca) or not sentenca[i+1].isalpha()):
            tokens.append('V')
            i += 1
            continue

        # Variável (sequência de letras)
        if c.isalpha():
            j = i
            while j < len(sentenca) and sentenca[j].isalpha():
                j += 1
            var = sentenca[i:j]
            tokens.append(var)
            i = j
            continue

        i += 1

    return tokens


class Parser:
    """
    Gramática (precedência crescente):
      expr     : bicon
      bicon    : impl ('<->' impl)*
      impl     : disjunc ('->' disjunc)*   (associatividade direita)
      disjunc  : conjunc ('V' conjunc)*
      conjunc  : neg ('^' neg)*
      neg      : '~' neg | atom
      atom     : VAR | '(' expr ')'
    """

    def __init__(self, tokens, valores):
        self.tokens = tokens
        self.pos = 0
        self.valores = valores

    def atual(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consumir(self, esperado=None):
        t = self.atual()
        if esperado and t != esperado:
            raise SyntaxError(f"Esperado '{esperado}', encontrado '{t}'")
        self.pos += 1
        return t

    def parse(self):
        resultado = self.expr()
        if self.atual() is not None:
            raise SyntaxError(f"Token inesperado: {self.atual()}")
        return resultado

    def expr(self):
        return self.bicon()

    def bicon(self):
        esq = self.impl()
        while self.atual() == '<->':
            self.consumir('<->')
            dir = self.impl()
            esq = (esq == dir)
        return esq

    def impl(self):
        esq = self.disjunc()
        if self.atual() == '->':
            self.consumir('->')
            dir = self.impl()  # associatividade à direita
            return (not esq) or dir
        return esq

    def disjunc(self):
        esq = self.conjunc()
        while self.atual() == 'V':
            self.consumir('V')
            dir = self.conjunc()
            esq = esq or dir
        return esq

    def conjunc(self):
        esq = self.neg()
        while self.atual() == '^':
            self.consumir('^')
            dir = self.neg()
            esq = esq and dir
        return esq

    def neg(self):
        if self.atual() == '~':
            self.consumir('~')
            return not self.neg()
        return self.atom()

    def atom(self):
        t = self.atual()
        if t == '(':
            self.consumir('(')
            val = self.expr()
            self.consumir(')')
            return val
        if t is not None and t not in ('~', '^', 'V', '->', '<->', '(', ')'):
            self.consumir()
            if t not in self.valores:
                raise NameError(f"Variável desconhecida: '{t}'")
            return self.valores[t]
        raise SyntaxError(f"Token inesperado: '{t}'")


def avaliar(sentenca, valores):
    tokens = tokenizar(sentenca)
    parser = Parser(tokens, valores)
    return parser.parse()


def calcular_tabela_verdade(sentenca):
    variaveis = extrair_variaveis(sentenca)
    if not variaveis:
        raise ValueError("Nenhuma variável encontrada na sentença.")

    combinacoes = list(itertools.product([False, True], repeat=len(variaveis)))

    linhas = []
    for combo in combinacoes:
        valores = dict(zip(variaveis, combo))
        resultado = avaliar(sentenca, valores)
        linhas.append((valores, resultado))

    return variaveis, linhas


def bool_str(v):
    return "V" if v else "F"


def imprimir_tabela(sentenca):
    print(f"\nSentença: {sentenca}")
    print("-" * 60)

    variaveis, linhas = calcular_tabela_verdade(sentenca)

    # Cabeçalho
    cabecalho = "  ".join(f"{v:^3}" for v in variaveis)
    cabecalho += f"  |  {sentenca}"
    print(cabecalho)
    print("-" * max(60, len(cabecalho) + 2))

    # Linhas
    for valores, resultado in linhas:
        linha = "  ".join(f"{bool_str(valores[v]):^3}" for v in variaveis)
        linha += f"  |  {bool_str(resultado)}"
        print(linha)

    print("-" * 60)


def main():
    print("=" * 60)
    print("      CALCULADORA DE TABELA VERDADE")
    print("=" * 60)
    print("Operadores suportados:")
    print("  ~p       → negação")
    print("  p ^ q    → conjunção (and)")
    print("  p V q    → disjunção (or)  [V maiúsculo]")
    print("  p -> q   → implicação")
    print("  p <-> q  → bicondicional")
    print("  ( )      → parênteses")
    print("Digite 'sair' para encerrar.\n")

    while True:
        try:
            entrada = input("Digite a sentença: ").strip()
            if entrada.lower() in ('sair', 'exit', 'quit'):
                print("Encerrando...")
                break
            if not entrada:
                continue
            imprimir_tabela(entrada)
        except (SyntaxError, NameError, ValueError) as e:
            print(f"Erro: {e}")
        except KeyboardInterrupt:
            print("\nEncerrando...")
            break


if __name__ == "__main__":
    # Testa os exemplos do enunciado
    exemplos = [
        "p <-> q V ~r",
        "(p <-> q) V ~r V q",
        "p ^ q -> (p V r)",
    ]

    print("=" * 60)
    print("         EXEMPLOS DE TESTE")
    print("=" * 60)
    for ex in exemplos:
        imprimir_tabela(ex)

    print("\n" + "=" * 60)
    # Inicia modo interativo
    main()
