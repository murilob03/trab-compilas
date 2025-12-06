class Node:
    pass


class Program(Node):
    def __init__(self, name, block):
        self.name = name
        self.block = block


class Block(Node):
    def __init__(self, var_decls, subroutines, compound):
        self.var_decls = var_decls  # lista ou None
        self.subroutines = subroutines  # lista ou None
        self.compound = compound  # nó do comando_composto


class SubroutineBlock(Node):
    def __init__(self, var_decls, compound):
        self.var_decls = var_decls  # lista OU None
        self.compound = compound  # comando_composto


class VarDecl(Node):
    def __init__(self, identifiers, typ):
        self.identifiers = identifiers  # lista de strings
        self.type = typ  # string: "integer" ou "boolean"


class Compound(Node):
    def __init__(self, commands):
        self.commands = commands  # lista de nós


class ProcDecl(Node):
    def __init__(self, name, params, block):
        self.name = name
        self.params = params  # lista de Params
        self.block = block  # bloco_subrot


class FuncDecl(Node):
    def __init__(self, name, params, return_type, block):
        self.name = name
        self.params = params
        self.return_type = return_type
        self.block = block


class Param(Node):
    def __init__(self, identifiers, typ):
        self.identifiers = identifiers  # lista de nomes
        self.typ = typ


class Assignment(Node):
    def __init__(self, identifier, expr):
        self.identifier = identifier  # string
        self.expr = expr  # nó de expressão


class If(Node):
    def __init__(self, condition, then_branch, else_branch=None):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch


class Read(Node):
    def __init__(self, ids):
        self.ids = ids  # lista de strings


class Write(Node):
    def __init__(self, exprs):
        self.exprs = exprs  # lista de expressões (AST)


class While(Node):
    def __init__(self, condition, body):
        self.condition = condition  # expressão (AST)
        self.body = body  # comando


class BinaryOp(Node):
    def __init__(self, left, op, right):
        self.left = left  # nó de expressão
        self.op = op  # string: '+', '-', '*', 'div', 'and', 'or', '=', '<>', ...
        self.right = right  # nó de expressão


class UnaryOp(Node):
    def __init__(self, op, expr):
        self.op = op  # 'not' ou '-' (unário)
        self.expr = expr  # nó de expressão


class BooleanLiteral(Node):
    def __init__(self, value):
        self.value = value  # True ou False


class Number(Node):
    def __init__(self, value):
        self.value = value  # normalmente int


class Variable(Node):
    def __init__(self, name):
        self.name = name  # string com o nome da variável


class ProcedureCall(Node):
    def __init__(self, name, args):
        self.name = name  # string
        self.args = args  # lista de expressões (AST)


class FunctionCall(Node):
    def __init__(self, name, args):
        self.name = name
        self.args = args  # lista de expressões (AST)
