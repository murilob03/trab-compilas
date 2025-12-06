import ply.lex as lex
import sys

# --- MODIFICAÇÃO v2 ---
# Atualização das palavras reservadas
palavras_reservadas = {
    'iniciar': 'INICIAR',
    'calculadin': 'CALCULADIN',
    'finalizar': 'FINALIZAR',
    'input': 'INPUT',
    'output': 'OUTPUT',
    
    # --- ADIÇÃO v2 ---
    # Tipos
    'real': 'REAL_TIPO',
    'bool': 'BOOL',

    # Literais Booleanos
    'true': 'TRUE',  # Token para a palavra-chave 'true' (K de Keyword)
    'false': 'FALSE', # Token para a palavra-chave 'false'

    # Condicionais
    'if': 'IF',
    'else': 'ELSE',

    # Operadores Lógicos
    'and': 'AND',
    'or': 'OR',
    'not': 'NOT'
    # ------------------
}

# Lista dos tokens
tokens = [
    # Identificadores e números
    'ID',         
    'REAL', # Este é o token para números (ex: 10.0, 5)

    # Operadores (v1)
    'PLUS',       # +
    'MINUS',      # -
    'TIMES',      # *
    'DIVIDE',     # /
    'EQUALS',     # =

    # Delimitadores (v1)
    'LPAREN',     # (
    'RPAREN',     # )
    'SEMICOL',    # ;
    'COLON',      # :
    'PERIOD',     # .

    # --- ADIÇÃO v2 ---
    # Novos Delimitadores
    'LBRACE',     # {
    'RBRACE',     # }

    # Novos Operadores Relacionais e Lógicos (símbolos)
    'EQ_EQ',      # ==
    'NOT_EQ',     # !=
    'LESS',       # <
    'GREATER',    # >
    'LESS_EQ',    # <=
    'GREATER_EQ'  # >=
    # ------------------

] + list(palavras_reservadas.values())


t_PLUS      = r'\+'      
t_MINUS     = r'-'
t_TIMES     = r'\*'      
t_DIVIDE    = r'/'
t_EQUALS    = r'='
t_LPAREN    = r'\('        
t_RPAREN    = r'\)'        
t_SEMICOL   = r';'
t_COLON     = r':'
t_PERIOD    = r'\.'

# --- ADIÇÃO v2 ---
# Expressões regulares para novos tokens
t_LBRACE    = r'\{'
t_RBRACE    = r'\}'
t_EQ_EQ     = r'=='
t_NOT_EQ    = r'!='

#Regras mais longas (<=) devem vir antes de regras mais curtas (<)
t_LESS_EQ   = r'<='
t_GREATER_EQ = r'>='
t_LESS      = r'<'
t_GREATER   = r'>'
# ------------------


#Regras de expressão regular para formação de tokens mais "complexos"
def t_REAL(t):
    r'\d+\.\d+|\d+'

    # Conversão para float
    t.value = float(t.value)
    return t

def t_ID(t):
    r'[a-z][a-z0-9]*'

    t.type = palavras_reservadas.get(t.value, 'ID')
    return t

def t_COMMENT(t):
    r'//.*'
    pass

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

t_ignore = ' \t'

def t_error(t):
    print(f"Caractere ilegal '{t.value[0]}' encontrado na linha {t.lineno}")
    t.lexer.skip(1) # Pula o caractere ilegal e continua a análise.


#chamada do lexer
lexer = lex.lex()


# Bloco __main__ para testar o lexer
if __name__ == '__main__':

    programa_fonte = ""
    with open(sys.argv[1],'r', encoding="utf-8") as f:
        programa_fonte = f.read()
   
    lexer.input(programa_fonte)

    while True:
        tok = lexer.token()
        if not tok:
            break      # Fim dos tokens
        print(tok)