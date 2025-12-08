from symbol_table import Symbol, SymbolTable


class SemanticAnalyzer:
    def __init__(self):
        self.table = SymbolTable()
        self.current_function = None

    # ==========================================
    # Dispatcher
    # ==========================================
    def analyze(self, node):
        method_name = "visit_" + node.__class__.__name__
        method = getattr(self, method_name, self.generic_visit)
        return method(node)

    def generic_visit(self, node):
        raise Exception(f"Semântica não implementada para {node.__class__.__name__}.")

    # ==========================================
    # Program (nível global = 0)
    # ==========================================
    def visit_Program(self, node):

        # programa está sempre no escopo global
        self.table.declare(
            Symbol(
                name=node.name,
                category="program",
                typ=None,
                level=self.table.current_level,
                scope_id=self.table.current_scope_id,
                offset=None,  # programa não tem offset
            )
        )

        # declara variáveis globais
        if node.block.var_decls:
            for decl in node.block.var_decls:
                self.analyze(decl)

        # declara subrotinas (apenas instalam na tabela)
        if node.block.subroutines:
            for sub in node.block.subroutines:
                self.analyze(sub)

        # corpo principal
        self.analyze(node.block.compound)

    # ==========================================
    # Compound
    # ==========================================
    def visit_Compound(self, node):
        for cmd in node.commands:
            self.analyze(cmd)

    # ==========================================
    # Declaração de variáveis
    # ==========================================
    def visit_VarDecl(self, node):
        scope_id = self.table.current_scope_id
        level = self.table.current_level

        for ident in node.identifiers:

            # checa se já existe no escopo atual
            if self.table.lookup_current_scope(ident):
                raise Exception(f"Variável '{ident}' já declarada no escopo atual.")

            # offset = próximo slot livre do escopo
            offset = self.table._scope_locals[scope_id]
            self.table._scope_locals[scope_id] += 1

            self.table.declare(
                Symbol(
                    name=ident,
                    category="var",
                    typ=node.typ,
                    level=level,
                    scope_id=scope_id,
                    offset=offset,
                )
            )

    # ==========================================
    # Declaração de procedimentos
    # ==========================================
    def visit_ProcDecl(self, node):

        scope_id = self.table.current_scope_id

        # registra o procedimento
        self.table.declare(
            Symbol(
                name=node.name,
                category="proc",
                typ=None,
                params=[p.typ for p in node.params],
                level=self.table.current_level,
                scope_id=scope_id,
                offset=None,  # procedures não têm offset
            )
        )

        # cria novo escopo para o corpo do procedure
        self.table.enter_scope()
        scope_id = self.table.current_scope_id
        level = self.table.current_level

        # declara parâmetros formais
        for param in node.params:
            for ident in param.identifiers:

                offset = self.table._scope_locals[scope_id]
                self.table._scope_locals[scope_id] += 1

                self.table.declare(
                    Symbol(
                        name=ident,
                        category="param",
                        typ=param.typ,
                        level=level,
                        scope_id=scope_id,
                        offset=offset,
                    )
                )

        # variáveis locais
        if node.block.var_decls:
            for decl in node.block.var_decls:
                self.analyze(decl)

        # comandos
        self.analyze(node.block.compound)

        # encerra escopo
        self.table.leave_scope()

    # ==========================================
    # Declaração de funções
    # ==========================================
    def visit_FuncDecl(self, node):

        # instala a função no escopo pai
        self.table.declare(
            Symbol(
                name=node.name,
                category="func",
                typ=node.return_type,
                params=[p.typ for p in node.params],
                level=self.table.current_level,
                scope_id=self.table.current_scope_id,
                offset=None,
            )
        )

        # abre escopo da função
        self.table.enter_scope()
        scope_id = self.table.current_scope_id
        level = self.table.current_level

        old_function = self.current_function
        self.current_function = node
        self.return_found = False

        # parâmetros
        for param in node.params:
            for ident in param.identifiers:

                offset = self.table._scope_locals[scope_id]
                self.table._scope_locals[scope_id] += 1

                self.table.declare(
                    Symbol(
                        name=ident,
                        category="param",
                        typ=param.typ,
                        level=level,
                        scope_id=scope_id,
                        offset=offset,
                    )
                )

        # variáveis locais
        if node.block.var_decls:
            for decl in node.block.var_decls:
                self.analyze(decl)

        # variável escondida para retorno (nome da função)
        ret_offset = self.table._scope_locals[scope_id]
        self.table._scope_locals[scope_id] += 1

        self.table.declare(
            Symbol(
                name=node.name,
                category="var",
                typ=node.return_type,
                level=level,
                scope_id=scope_id,
                offset=ret_offset,
            )
        )

        # corpo da função
        self.analyze(node.block.compound)

        if not self.return_found:
            raise Exception(
                f"Função '{node.name}' deve retornar um valor do tipo {node.return_type}."
            )

        self.table.leave_scope()
        self.current_function = old_function

    # ==========================================
    # Atribuição
    # ==========================================
    def visit_Assignment(self, node):
        sym = self.table.lookup(node.identifier)
        if not sym:
            raise Exception(
                f"Variável '{node.identifier}' não declarada no escopo atual."
            )

        expr_type = self.analyze(node.expr)

        if sym.type != expr_type:
            raise Exception(
                f"Tipo incompatível: '{node.identifier}' é {sym.type}, "
                f"a expressão é {expr_type}."
            )

        if (
            self.current_function is not None
            and node.identifier == self.current_function.name
        ):
            self.return_found = True
            if expr_type != self.current_function.return_type:
                raise Exception(f"Retorno inválido para função '{node.identifier}'.")

    # ==========================================
    # Expressões e operadores
    # ==========================================
    def visit_Number(self, node):
        return "integer"

    def visit_BooleanLiteral(self, node):
        return "boolean"

    def visit_Variable(self, node):
        sym = self.table.lookup(node.name)
        if not sym:
            raise Exception(f"Variável '{node.name}' não declarada ou fora do escopo.")
        return sym.type

    def visit_UnaryOp(self, node):
        t = self.analyze(node.expr)
        if node.op == "-":
            if t != "integer":
                raise Exception("'-' unário só funciona com integer.")
            return "integer"
        elif node.op == "not":
            if t != "boolean":
                raise Exception("'not' só funciona com boolean.")
            return "boolean"

    def visit_BinaryOp(self, node):
        left = self.analyze(node.left)
        right = self.analyze(node.right)

        if node.op in {"+", "-", "*", "div"}:
            if left != "integer" or right != "integer":
                raise Exception(f"'{node.op}' exige integer.")
            return "integer"

        if node.op in {"and", "or"}:
            if left != "boolean" or right != "boolean":
                raise Exception(f"'{node.op}' exige boolean.")
            return "boolean"

        if node.op in {"=", "<>", "<", "<=", ">", ">="}:
            if left != right:
                raise Exception(f"'{node.op}' exige operandos do mesmo tipo.")
            return "boolean"

        raise Exception(f"Operador desconhecido: {node.op}")

    # ==========================================
    # If / While
    # ==========================================
    def visit_If(self, node):
        t = self.analyze(node.condition)
        if t != "boolean":
            raise Exception("Condição de if deve ser boolean.")
        self.analyze(node.then_branch)
        if node.else_branch:
            self.analyze(node.else_branch)

    def visit_While(self, node):
        t = self.analyze(node.condition)
        if t != "boolean":
            raise Exception("Condição de while deve ser boolean.")
        self.analyze(node.body)

    # ==========================================
    # I/O
    # ==========================================
    def visit_Read(self, node):
        for ident in node.ids:
            if not self.table.lookup(ident):
                raise Exception(f"Variável '{ident}' não declarada no read.")

    def visit_Write(self, node):
        for expr in node.exprs:
            self.analyze(expr)

    # ==========================================
    # Chamadas de função e procedimento
    # ==========================================
    def visit_FunctionCall(self, node):
        sym = self.table.lookup(node.name)
        if not sym or sym.category != "func":
            raise Exception(f"'{node.name}' não é uma função.")

        if len(node.args) != len(sym.params):
            raise Exception(f"Função '{node.name}' espera {len(sym.params)} args.")

        for arg, expected in zip(node.args, sym.params):
            t = self.analyze(arg)
            if t != expected:
                raise Exception(f"Argumento inválido na função '{node.name}'.")

        return sym.type

    def visit_ProcedureCall(self, node):
        sym = self.table.lookup(node.name)
        if not sym or sym.category != "proc":
            raise Exception(f"'{node.name}' não é um procedimento.")

        if len(node.args) != len(sym.params):
            raise Exception(
                f"Procedimento '{node.name}' espera {len(sym.params)} args."
            )

        for arg, expected in zip(node.args, sym.params):
            t = self.analyze(arg)
            if t != expected:
                raise Exception(f"Argumento inválido no procedimento '{node.name}'.")
