import ply.lex as lex
import sys

# -----------------------------
# Lista de tokens
# -----------------------------

tokens = [
    # Identificadores e números
    "ID",
    "NUMBER",
    # Operadores
    "PLUS",
    "MINUS",
    "TIMES",
    "EQ",
    "NE",
    "LT",
    "LE",
    "GT",
    "GE",
    "ASSIGN",
    # Símbolos
    "LPAREN",
    "RPAREN",
    "DOT",
    "COMMA",
    "SEMICOLON",
    "COLON",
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

t_PLUS = r"\+"
t_MINUS = r"-"
t_TIMES = r"\*"
t_EQ = r"="
t_NE = r"<>"
t_LE = r"<="
t_LT = r"<"
t_GE = r">="
t_GT = r">"
t_ASSIGN = r":="
t_COLON = r":"
t_LPAREN = r"\("
t_RPAREN = r"\)"
t_DOT = r"\."
t_COMMA = r","
t_SEMICOLON = r";"

# -----------------------------
# Tokens mais complexos
# -----------------------------


def t_ID(t):
    r"[a-zA-Z][a-zA-Z0-9_]*"
    # Verifica se é uma palavra reservada
    if t.value in reserved:
        t.type = reserved[t.value]
    return t


def t_NUMBER(t):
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