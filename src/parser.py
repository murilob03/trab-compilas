import ply.yacc as yacc
import ast_model as ast
from lexer import tokens

# -----------------------------
# Regras da gramática
# -----------------------------


# ============================================================
#  PROGRAMA
#  <programa> ::= 'program' <identificador> ';' <bloco> '.'
# ============================================================
def p_programa(p):
    """programa : PROGRAM ID PTVG bloco PT"""
    p[0] = ast.Program(name=p[2], block=p[4])


# ============================================================
#  BLOCO PRINCIPAL
#  <bloco> ::= [ <seção_variaveis> ] [ <seção_subrotinas> ] <comando_composto>
# ============================================================
def p_bloco(p):
    """bloco : opt_secao_var opt_secao_subrot comando_composto"""
    p[0] = ast.Block(var_decls=p[1], subroutines=p[2], compound=p[3])


# ------------------------------------------------------------
#  Seções opcionais
# ------------------------------------------------------------
def p_opt_secao_var(p):
    """opt_secao_var : secao_var"""
    p[0] = p[1]


def p_opt_secao_var_empty(p):
    """opt_secao_var :"""
    p[0] = None


def p_opt_secao_subrot(p):
    """opt_secao_subrot : secao_subrot"""
    p[0] = p[1]


def p_opt_secao_subrot_empty(p):
    """opt_secao_subrot :"""
    p[0] = None


# ============================================================
#  DECLARAÇÃO DE VARIÁVEIS
#  <seção_declaração_variáveis> ::= 'var' <declaração_variáveis> ';'
#                                   { <declaração_variáveis> ';' }
# ============================================================
def p_secao_var(p):
    """secao_var : VAR lista_decl_var"""
    p[0] = p[2]


# ------------------------------------------------------------
#  Lista de declarações de variáveis
# ------------------------------------------------------------
def p_lista_decl_var_1(p):
    """lista_decl_var : decl_var PTVG"""
    p[0] = [p[1]]


def p_lista_decl_var_2(p):
    """lista_decl_var : lista_decl_var decl_var PTVG"""
    p[1].append(p[2])
    p[0] = p[1]


# ------------------------------------------------------------
#  Declaração de variável
#  <decl_var> ::= <lista_identificadores> ':' <tipo>
# ------------------------------------------------------------
def p_decl_var(p):
    """decl_var : lista_ids DOISPT tipo"""
    p[0] = ast.VarDecl(identifiers=p[1], typ=p[3])


# ------------------------------------------------------------
#  Lista de identificadores
#  <lista_ids> ::= ID { ',' ID }
# ------------------------------------------------------------
def p_lista_ids_1(p):
    """lista_ids : ID"""
    p[0] = [p[1]]


def p_lista_ids_2(p):
    """lista_ids : lista_ids VG ID"""
    p[1].append(p[3])
    p[0] = p[1]


# ------------------------------------------------------------
#  Tipo
#  <tipo> ::= 'integer' | 'boolean'
# ------------------------------------------------------------
def p_tipo(p):
    """tipo : INTEGER_TYPE
    | BOOLEAN_TYPE"""
    p[0] = p[1]


# ============================================================
#  DECLARAÇÃO DE SUBROTINAS
#  { <subrotina> ';' }
# ============================================================
def p_secao_subrot(p):
    """secao_subrot : lista_subrotinas"""
    p[0] = p[1]


# ------------------------------------------------------------
#  Lista de subrotinas
# ------------------------------------------------------------
def p_lista_subrotinas_1(p):
    """lista_subrotinas : subrotina PTVG"""
    p[0] = [p[1]]


def p_lista_subrotinas_2(p):
    """lista_subrotinas : lista_subrotinas subrotina PTVG"""
    p[1].append(p[2])
    p[0] = p[1]


# ------------------------------------------------------------
#  Subrotina
# ------------------------------------------------------------
def p_subrotina(p):
    """subrotina : declaracao_procedimento
    | declaracao_funcao"""
    p[0] = p[1]


# ============================================================
#  DECLARAÇÃO DE PROCEDIMENTO
#  <declaracao_procedimento> ::= 'procedure' ID [params] ';' <bloco_subrot>
# ============================================================
def p_declaracao_procedimento(p):
    """declaracao_procedimento : PROCEDURE ID opt_parametros_formais PTVG bloco_subrot"""
    p[0] = ast.ProcDecl(name=p[2], params=p[3], block=p[5])


# ============================================================
#  DECLARAÇÃO DE FUNÇÃO
#  <declaracao_funcao> ::= 'function' ID [params] ':' <tipo> ';' <bloco_subrot>
# ============================================================
def p_declaracao_funcao(p):
    """declaracao_funcao : FUNCTION ID opt_parametros_formais DOISPT tipo PTVG bloco_subrot"""
    p[0] = ast.FuncDecl(name=p[2], params=p[3], return_type=p[5], block=p[7])


# ============================================================
#  PARÂMETROS FORMAIS (OPCIONAIS)
# ============================================================
def p_opt_parametros_formais(p):
    """opt_parametros_formais : parametros_formais"""
    p[0] = p[1]


def p_opt_parametros_formais_empty(p):
    """opt_parametros_formais :"""
    p[0] = []


# ------------------------------------------------------------
#  Lista de parâmetros formais
# ------------------------------------------------------------
def p_parametros_formais(p):
    """parametros_formais : ABREPAR lista_parametros FECHAPAR"""
    p[0] = p[2]


def p_lista_parametros_1(p):
    """lista_parametros : decl_param"""
    p[0] = [p[1]]


def p_lista_parametros_2(p):
    """lista_parametros : lista_parametros PTVG decl_param"""
    p[1].append(p[3])
    p[0] = p[1]


def p_decl_param(p):
    """decl_param : lista_ids DOISPT tipo"""
    p[0] = ast.Param(identifiers=p[1], typ=p[3])


# ============================================================
#  BLOCO DE SUBROTINA
#  <bloco_subrot> ::= [ <seção_variaveis> ] <comando_composto>
# ============================================================
def p_bloco_subrot(p):
    """bloco_subrot : opt_secao_var comando_composto"""
    p[0] = ast.SubroutineBlock(var_decls=p[1], compound=p[2])


# ============================================================
#  COMANDO COMPOSTO
#  <comando_composto> ::= 'begin' lista_comandos 'end'
# ============================================================
def p_comando_composto(p):
    """comando_composto : BEGIN lista_comandos END"""
    p[0] = ast.Compound(commands=p[2])


# ------------------------------------------------------------
#  Lista de comandos
# ------------------------------------------------------------
def p_lista_comandos_1(p):
    """lista_comandos : comando"""
    p[0] = [p[1]]


def p_lista_comandos_2(p):
    """lista_comandos : lista_comandos PTVG comando"""
    p[1].append(p[3])
    p[0] = p[1]


# ------------------------------------------------------------
#  Comandos
# ------------------------------------------------------------
def p_comando(p):
    """comando : comando_composto
    | atribuicao
    | condicional
    | leitura
    | escrita
    | repeticao
    | chamada_procedimento"""
    p[0] = p[1]


# ============================================================
#  ATRIBUIÇÃO
# ============================================================
def p_atribuicao(p):
    """atribuicao : ID ATRIB expressao"""
    p[0] = ast.Assignment(identifier=p[1], expr=p[3])


# ==========================================================
#  CONDICIONAL (IF / THEN / ELSE)
# ==========================================================


def p_condicional_if(p):
    """condicional : IF expressao THEN comando"""
    p[0] = ast.If(condition=p[2], then_branch=p[4], else_branch=None)


def p_condicional_if_else(p):
    """condicional : IF expressao THEN comando ELSE comando"""
    p[0] = ast.If(condition=p[2], then_branch=p[4], else_branch=p[6])


# ==========================================================
# LEITURA
# <leitura> ::= 'read' '(' <lista_identificadores> ')'
# ==========================================================
def p_leitura(p):
    """leitura : READ ABREPAR lista_ids FECHAPAR"""
    p[0] = ast.Read(ids=p[3])


# ==========================================================
# ESCRITA
# <escrita> ::= 'write' '(' <lista_expressões> ')'
# ==========================================================
def p_escrita(p):
    """escrita : WRITE ABREPAR lista_exp FECHAPAR"""
    p[0] = ast.Write(exprs=p[3])


# ==========================================================
# LISTA DE EXPRESSÕES
# ==========================================================
def p_lista_exp_1(p):
    """lista_exp : expressao"""
    p[0] = [p[1]]


def p_lista_exp_2(p):
    """lista_exp : lista_exp VG expressao"""
    p[1].append(p[3])
    p[0] = p[1]


# ==========================================================
# REPETIÇÃO (WHILE / DO)
# <repeticao> ::= 'while' <expressao> 'do' <comando>
# ==========================================================
def p_repeticao(p):
    """repeticao : WHILE expressao DO comando"""
    p[0] = ast.While(condition=p[2], body=p[4])


# ==========================================================
#  EXPRESSÕES
#  Níveis:
#    - expressao          : relacional
#    - expressao_simples  : +, -, or
#    - termo              : *, div, and
#    - fator              : base (id, num, parênteses, not, -)
# ==========================================================


# ----------------------------------------------------------
# expressao
# expressao ::= expressao_simples
#             | expressao_simples relacao expressao_simples
# ----------------------------------------------------------
def p_expressao_relacional(p):
    """expressao : expressao_simples relacao expressao_simples"""
    p[0] = ast.BinaryOp(left=p[1], op=p[2], right=p[3])


def p_expressao_simples_only(p):
    """expressao : expressao_simples"""
    p[0] = p[1]


# ----------------------------------------------------------
# relacao
# relacao ::= '=' | '<>' | '<' | '<=' | '>' | '>='
# ----------------------------------------------------------
def p_relacao(p):
    """relacao : IGUAL
    | DIF
    | MENOR
    | MENOR_IGUAL
    | MAIOR
    | MAIOR_IGUAL"""
    p[0] = p[1]


# ----------------------------------------------------------
# expressao_simples
# expressao_simples ::= termo
#                     | expressao_simples '+' termo
#                     | expressao_simples '-' termo
#                     | expressao_simples 'or' termo
# ----------------------------------------------------------
def p_expressao_simples_termo(p):
    """expressao_simples : termo"""
    p[0] = p[1]


def p_expressao_simples_add(p):
    """expressao_simples : expressao_simples MAIS termo"""
    p[0] = ast.BinaryOp(left=p[1], op="+", right=p[3])


def p_expressao_simples_sub(p):
    """expressao_simples : expressao_simples MENOS termo"""
    p[0] = ast.BinaryOp(left=p[1], op="-", right=p[3])


def p_expressao_simples_or(p):
    """expressao_simples : expressao_simples OR termo"""
    p[0] = ast.BinaryOp(left=p[1], op="or", right=p[3])


# ----------------------------------------------------------
# termo
# termo ::= fator
#         | termo '*' fator
#         | termo 'div' fator
#         | termo 'and' fator
# ----------------------------------------------------------
def p_termo_fator(p):
    """termo : fator"""
    p[0] = p[1]


def p_termo_mul(p):
    """termo : termo MUL fator"""
    p[0] = ast.BinaryOp(left=p[1], op="*", right=p[3])


def p_termo_div(p):
    """termo : termo DIV fator"""
    p[0] = ast.BinaryOp(left=p[1], op="div", right=p[3])


def p_termo_and(p):
    """termo : termo AND fator"""
    p[0] = ast.BinaryOp(left=p[1], op="and", right=p[3])


# ----------------------------------------------------------
# fator
# fator ::= ID
#         | NUM
#         | TRUE
#         | FALSE
#         | '(' expressao ')'
#         | 'not' fator
#         | '-' fator
#         | chamada_funcao      (vamos adicionar depois)
# ----------------------------------------------------------
def p_fator_id(p):
    """fator : ID"""
    p[0] = ast.Variable(name=p[1])


def p_fator_num(p):
    """fator : NUM"""
    p[0] = ast.Number(value=p[1])


def p_fator_bool_true(p):
    """fator : TRUE"""
    p[0] = ast.BooleanLiteral(True)


def p_fator_bool_false(p):
    """fator : FALSE"""
    p[0] = ast.BooleanLiteral(False)


def p_fator_parenteses(p):
    """fator : ABREPAR expressao FECHAPAR"""
    p[0] = p[2]


def p_fator_not(p):
    """fator : NOT fator"""
    p[0] = ast.UnaryOp(op="not", expr=p[2])


def p_fator_unario_menos(p):
    """fator : MENOS fator"""
    p[0] = ast.UnaryOp(op="-", expr=p[2])


def p_fator_chamada_funcao(p):
    """fator : chamada_funcao"""
    p[0] = p[1]


def p_chamada_funcao(p):
    """chamada_funcao : ID ABREPAR lista_exp FECHAPAR
    | ID ABREPAR FECHAPAR"""
    if len(p) == 5:
        args = p[3]
    else:
        args = []
    p[0] = ast.FunctionCall(name=p[1], args=args)


# ==========================================================
# CHAMADA DE PROCEDIMENTO (como comando)
# ==========================================================
def p_chamada_procedimento(p):
    """chamada_procedimento : ID ABREPAR lista_exp FECHAPAR
    | ID ABREPAR FECHAPAR"""
    if len(p) == 5:
        args = p[3]
    else:
        args = []
    p[0] = ast.ProcedureCall(name=p[1], args=args)


# -----------------------------
# Erro sintático
# -----------------------------
def p_error(p):
    if p:
        print(f"Erro sintático próximo ao token '{p.value}' na linha {p.lineno}")
    else:
        print("Erro sintático: fim inesperado do arquivo")


# -----------------------------
# Criando o parser
# -----------------------------
parser = yacc.yacc()
