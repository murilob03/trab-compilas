import ply.lex as lex
import sys

# -----------------------------
# Lista de tokens
# -----------------------------

tokens = [
    # Identificadores e números
    "ID",
    "NUM",
    # Operadores
    "MAIS",
    "MENOS",
    "MUL",
    "IGUAL",
    "DIF",
    "MENOR",
    "MENOR_IGUAL",
    "MAIOR",
    "MAIOR_IGUAL",
    "ATRIB",
    # Símbolos
    "ABREPAR",
    "FECHAPAR",
    "PT",
    "VG",
    "PTVG",
    "DOISPT",
]

# Palavras reservadas (case-sensitive)
reserved = {
    "program": "PROGRAM",
    "var": "VAR",
    "procedure": "PROCEDURE",
    "function": "FUNCTION",
    "begin": "BEGIN",
    "end": "END",
    "false": "FALSE",
    "true": "TRUE",
    "if": "IF",
    "then": "THEN",
    "else": "ELSE",
    "while": "WHILE",
    "do": "DO",
    "read": "READ",
    "write": "WRITE",
    "and": "AND",
    "or": "OR",
    "not": "NOT",
    "div": "DIV",
    "integer": "INTEGER_TYPE",
    "boolean": "BOOLEAN_TYPE",
}

# Adiciona as palavras reservadas à lista de tokens
tokens = tokens + list(reserved.values())

# -----------------------------
# Expressões regulares dos tokens simples
# -----------------------------

t_MAIS = r"\+"
t_MENOS = r"-"
t_MUL = r"\*"
t_IGUAL = r"="
t_DIF = r"<>"
t_MENOR_IGUAL = r"<="
t_MENOR = r"<"
t_MAIOR_IGUAL = r">="
t_MAIOR = r">"
t_ATRIB = r":="
t_DOISPT = r":"
t_ABREPAR = r"\("
t_FECHAPAR = r"\)"
t_PT = r"\."
t_VG = r","
t_PTVG = r";"

# -----------------------------
# Tokens mais complexos
# -----------------------------


def t_ID(t):
    r"[a-zA-Z][a-zA-Z0-9_]*"
    # Verifica se é uma palavra reservada
    if t.value in reserved:
        t.type = reserved[t.value]
    return t


def t_NUM(t):
    r"\d+"
    t.value = int(t.value)
    return t


# Ignorar espaços, tabs e \r
t_ignore = " \t\r"


# Quebra de linha (conta linhas)
def t_newline(t):
    r"\n+"
    t.lexer.lineno += len(t.value)


# Tratamento de erro
def t_error(t):
    print(f"Caractere ilegal: '{t.value[0]}' na linha {t.lexer.lineno}")
    t.lexer.skip(1)


# Constrói o lexer
lexer = lex.lex()

# -----------------------------
# Execução via linha de comando
# -----------------------------
if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Uso: python3 lexer.py <arquivo.rascal>")
        sys.exit(1)

    filename = sys.argv[1]
    try:
        with open(filename, 'r') as f:
            data = f.read()
    except FileNotFoundError:
        print(f"Arquivo não encontrado: {filename}")
        sys.exit(1)

    lexer.input(data)

    for tok in lexer:
        print(tok)