import ply.yacc as yacc
import sys
import lex_calculadinv2 
import pprint

tabelaSimbolos = {}
tokens = lex_calculadinv2.tokens

def p_S(p):
    'S : INICIAR CALCULADIN COLON E FINALIZAR CALCULADIN PERIOD'
    p[0] = ('S', p[1], p[2], p[3], p[4], p[5], p[6], p[7])

def p_E_vazio(p):
    'E :'
    p[0] = ('E_vazio',)

def p_E_geral(p):
    '''E : DECLARACAO E 
         | EXPRESSAO E
         | FUNCAO E
         | CONDICIONAL E'''
    p[0] = ('E', p[1], p[2])

# v2: Novas regras para DECLARACAO e TIPO ---
def p_DECLARACAO(p):
    'DECLARACAO : TIPO ID SEMICOL'

    tipo_var = p[1] 
    id_var = p[2]

    p[0] = ('DECLARACAO', p[1], p[2], p[3])

def p_TIPO(p):
    '''TIPO : REAL_TIPO
            | BOOL'''
    
    p[0] = p[1] 


def p_FUNCAO(p):
    '''FUNCAO : INPUT FIM_FUNC
              | OUTPUT FIM_FUNC'''

    p[0] = ('FUNCAO', p[1], p[2])

def p_FIMFUNC(p):
    'FIM_FUNC : LPAREN ID RPAREN SEMICOL'
    p[0] = ('FIM_FUNC', p[1], p[2], p[3], p[4])


def p_EXPRESSAO(p):
    'EXPRESSAO : ID EQUALS CALCULO SEMICOL'
    
    p[0] = ('EXPRESSAO', p[1], p[2], p[3], p[4])

# v2: Nova regra CONDICIONAL
def p_CONDICIONAL(p):
    '''CONDICIONAL : IF LPAREN CALCULO RPAREN LBRACE E RBRACE
                   | IF LPAREN CALCULO RPAREN LBRACE E RBRACE ELSE LBRACE E RBRACE'''
    
    if len(p) == 8: # if sem else
        p[0] = ('CONDICIONAL_IF', p[1], p[2], p[3], p[4], p[5], p[6], p[7])
    else: # if com else
        p[0] = ('CONDICIONAL_IF_ELSE', p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8], p[9], p[10], p[11])


def p_CALCULO(p):
    # v2: Adiciona TRUE e FALSE 
    '''CALCULO : ID SEQ_CALCULO 
               | REAL SEQ_CALCULO
               | TRUE SEQ_CALCULO
               | FALSE SEQ_CALCULO'''
            
    p[0] = ('CALCULO', p[1], p[2])

def p_SEQ_CALCULO_VAZIO(p):
    'SEQ_CALCULO :'
    p[0] = ('SEQ_CALCULO_vazio',)

def p_SEQ_CALCULO(p):
    'SEQ_CALCULO : OPERADOR RESTO_CALCULO'
    p[0] = ('SEQ_CALCULO', p[1], p[2])

def p_OPERADOR(p):
    # v2: Adiciona novos operadores
    '''OPERADOR : PLUS 
                | MINUS 
                | TIMES 
                | DIVIDE
                | AND
                | OR
                | NOT
                | EQ_EQ
                | NOT_EQ
                | LESS
                | GREATER
                | LESS_EQ
                | GREATER_EQ'''
    p[0] = ('OPERADOR', p[1])

def p_RESTO_CALCULO(p):
    # v2: Adiciona TRUE e FALSE ---
    '''RESTO_CALCULO : ID SEQ_CALCULO 
                     | REAL SEQ_CALCULO
                     | TRUE SEQ_CALCULO
                     | FALSE SEQ_CALCULO'''

    p[0] = ('RESTO_CALCULO', p[1], p[2])

def erro_semantico(mensagem, linha):
    print(f"Erro Semântico (Linha {linha}): {mensagem}")
    sys.exit(1)

def p_error(p):
    if p:
        print(f"Erro sintático. Token inesperado do tipo '{p.type}', valor '{p.value}' em linha {p.lineno}, coluna {p.lexpos}.")
        sys.exit(1)
    else:
        print("Erro de sintaxe. Atingiu o fim do arquivo sem fazer o parsing com uma regra inicial.")
        sys.exit(1)


if __name__ == '__main__':

    programa_fonte = ""
    with open(sys.argv[1],'r', encoding="utf-8") as f:
        programa_fonte = f.read()
   
    lexerEstrutura = lex_calculadinv2.lexer

    ast = yacc.yacc(start='S').parse(programa_fonte, lexer=lexerEstrutura)

    if ast:
        print("\nAnálise Sintática realizada com sucesso.")

        #visualizacao da arvore sintatica abstrata        
        pprint.pprint(ast)
        
            
    else:
        print("\nNão foi possível gerar a AST (Erro sintático ou semântico).")