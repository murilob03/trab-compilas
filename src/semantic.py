from symbol_table import Symbol, SymbolTable


class SemanticAnalyzer:
    def __init__(self):
        self.table = SymbolTable()
        self.current_function = None

    def analyze(self, node):
        method_name = "visit_" + node.__class__.__name__
        method = getattr(self, method_name, self.generic_visit)
        return method(node)

    def generic_visit(self, node):
        raise Exception(f"Semântica não implementada para {node.__class__.__name__}.")

    def visit_Program(self, node):
        # programa está sempre no escopo global (scope_id = 0, level = 0)
        self.table.declare(
            Symbol(
                name=node.name,
                category="program",
                typ=None,
                level=self.table.current_level,
                scope_id=self.table.current_scope_id,
            )
        )

        # declarações globais de variáveis
        if node.block.var_decls:
            for decl in node.block.var_decls:
                self.analyze(decl)

        # declarações de subrotinas (ainda só instala cabeçalhos)
        if node.block.subroutines:
            for sub in node.block.subroutines:
                # na primeira passada, a gente pode só registrar a existência
                # mas já vou direto pra visita do nó, que se encarrega disso:
                self.analyze(sub)

        # comandos do bloco principal
        self.analyze(node.block.compound)

    def visit_Compound(self, node):
        # Apenas percorre a lista de comandos e analisa cada um
        for cmd in node.commands:
            self.analyze(cmd)

    def visit_VarDecl(self, node):
        for ident in node.identifiers:
            if self.table.lookup_current_scope(ident):
                raise Exception(f"Variável '{ident}' já declarada no escopo atual.")

            self.table.declare(
                Symbol(
                    name=ident,
                    category="var",
                    typ=node.typ,  # "integer" ou "boolean"
                    level=self.table.current_level,
                    scope_id=self.table.current_scope_id,
                )
            )

    def visit_ProcDecl(self, node):
        # (1) Instala o PROCEDURE no escopo atual (normalmente o global)
        self.table.declare(
            Symbol(
                name=node.name,
                category="proc",
                typ=None,  # procedimento não retorna nada
                params=[p.typ for p in node.params],  # tipos dos parâmetros
                level=self.table.current_level,
                scope_id=self.table.current_scope_id,
            )
        )

        # (2) Entramos no escopo da subrotina
        self.table.enter_scope()

        # (3) Declarar parâmetros formais
        for param in node.params:
            for ident in param.identifiers:
                self.table.declare(
                    Symbol(
                        name=ident,
                        category="param",
                        typ=param.typ,
                        level=self.table.current_level,
                        scope_id=self.table.current_scope_id,
                    )
                )

        # (4) Declarar variáveis locais (se existirem)
        if node.block.var_decls:
            for decl in node.block.var_decls:
                self.analyze(decl)

        # (5) Analisar comandos dentro da subrotina
        self.analyze(node.block.compound)

        # (6) Sair do escopo
        self.table.leave_scope()

    def visit_FuncDecl(self, node):
        # (1) Instalar a FUNÇÃO no escopo atual (normalmente o global)
        self.table.declare(
            Symbol(
                name=node.name,
                category="func",
                typ=node.return_type,
                params=[node.params[0].typ for p in node.params[0].identifiers],
                level=self.table.current_level,
                scope_id=self.table.current_scope_id,
            )
        )

        # (2) Entrar no escopo da função
        self.table.enter_scope()

        # Guardar função atual (para verificar retorno)
        old_function = self.current_function
        self.current_function = node
        self.return_found = False

        # (3) Declarar parâmetros formais
        for param in node.params:
            for ident in param.identifiers:
                self.table.declare(
                    Symbol(
                        name=ident,
                        category="param",
                        typ=param.typ,
                        level=self.table.current_level,
                        scope_id=self.table.current_scope_id,
                    )
                )

        # (4) Declarar variáveis locais
        if node.block.var_decls:
            for decl in node.block.var_decls:
                self.analyze(decl)

        # (5) Declarar variável de retorno com mesmo nome da função
        self.table.declare(
            Symbol(
                name=node.name,
                category="var",  # é uma variável local dentro da função
                typ=node.return_type,
                level=self.table.current_level,
                scope_id=self.table.current_scope_id,
            )
        )

        # (6) Analisar corpo da função (compound)
        self.analyze(node.block.compound)

        # (7) Verificar se houve retorno
        if not self.return_found:
            raise Exception(
                f"Função '{node.name}' deve retornar um valor do tipo {node.return_type}."
            )

        # (8) Sair do escopo
        self.table.leave_scope()

        # Restaurar função anterior
        self.current_function = old_function

    def visit_Assignment(self, node):
        # 1. Buscar a variável LHS
        sym = self.table.lookup(node.identifier)
        if not sym:
            raise Exception(
                f"Variável '{node.identifier}' não declarada no escopo atual."
            )

        # 2. Analisar a expressão à direita (retorna tipo)
        expr_type = self.analyze(node.expr)

        # 3. Verificar compatibilidade de tipos
        if sym.type != expr_type:
            raise Exception(
                f"Tipo incompatível na atribuição: variável '{node.identifier}' "
                f"é do tipo {sym.type}, mas expressão é do tipo {expr_type}."
            )

        # 4. CASO ESPECIAL: estamos atribuindo ao nome da função?
        if (
            self.current_function is not None
            and node.identifier == self.current_function.name
        ):
            # marca que houve retorno
            self.return_found = True

            # verificar se tipo bate com o tipo da função
            if expr_type != self.current_function.return_type:
                raise Exception(
                    f"Retorno de função '{self.current_function.name}' "
                    f"deve ser do tipo {self.current_function.return_type}, "
                    f"mas recebeu {expr_type}."
                )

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
        expr_type = self.analyze(node.expr)

        if node.op == "-":
            if expr_type != "integer":
                raise Exception(
                    f"Operador unário '-' requer operando do tipo integer, "
                    f"mas recebeu {expr_type}."
                )
            return "integer"
        elif node.op == "not":
            if expr_type != "boolean":
                raise Exception(
                    f"Operador unário 'not' requer operando do tipo boolean, "
                    f"mas recebeu {expr_type}."
                )
            return "boolean"
        else:
            raise Exception(f"Operador unário desconhecido: {node.op}")

    def visit_BinaryOp(self, node):
        left_type = self.analyze(node.left)
        right_type = self.analyze(node.right)

        # aritméticos
        if node.op in {"+", "-", "*", "div"}:
            if left_type != "integer" or right_type != "integer":
                raise Exception(
                    f"Operador '{node.op}' requer operandos do tipo integer, "
                    f"mas recebeu {left_type} e {right_type}."
                )
            return "integer"

        # lógicos
        elif node.op in {"and", "or"}:
            if left_type != "boolean" or right_type != "boolean":
                raise Exception(
                    f"Operador '{node.op}' requer operandos do tipo boolean, "
                    f"mas recebeu {left_type} e {right_type}."
                )
            return "boolean"

        # comparações
        elif node.op in {"=", "<>", "<", "<=", ">", ">="}:
            if left_type != right_type:
                raise Exception(
                    f"Operador de comparação '{node.op}' requer operandos do mesmo tipo, "
                    f"mas recebeu {left_type} e {right_type}."
                )
            return "boolean"

        else:
            raise Exception(f"Operador binário desconhecido: {node.op}")

    def visit_If(self, node):
        cond_type = self.analyze(node.condition)
        if cond_type != "boolean":
            raise Exception(
                f"Condição do 'if' deve ser do tipo boolean, mas recebeu {cond_type}."
            )

        self.analyze(node.then_branch)
        if node.else_branch:
            self.analyze(node.else_branch)

    def visit_While(self, node):
        cond_type = self.analyze(node.condition)
        if cond_type != "boolean":
            raise Exception(
                f"Condição do 'while' deve ser do tipo boolean, mas recebeu {cond_type}."
            )

        self.analyze(node.body)

    def visit_Read(self, node):
        for ident in node.ids:
            sym = self.table.lookup(ident)
            if not sym:
                raise Exception(f"Variável '{ident}' não declarada para leitura.")

    def visit_Write(self, node):
        for expr in node.exprs:
            self.analyze(expr)

    def visit_FunctionCall(self, node):
        # 1. Buscar símbolo da função
        sym = self.table.lookup(node.name)
        if not sym or sym.category != "func":
            raise Exception(
                f"'{node.name}' não é uma função declarada no escopo atual."
            )

        # 2. Validar quantidade de argumentos
        if len(node.args) != len(sym.params):
            raise Exception(
                f"A função '{node.name}' espera {len(sym.params)} argumento(s), "
                f"mas recebeu {len(node.args)}."
            )

        # 3. Validar tipos dos argumentos
        for arg_node, expected_type in zip(node.args, sym.params):
            arg_type = self.analyze(arg_node)
            if arg_type != expected_type:
                raise Exception(
                    f"Tipo inválido no argumento da função '{node.name}': "
                    f"esperado {expected_type}, recebeu {arg_type}."
                )

        # 4. Tipo resultante é o tipo de retorno da função
        return sym.type

    def visit_ProcedureCall(self, node):
        # 1. Buscar símbolo do procedimento
        sym = self.table.lookup(node.name)
        if not sym or sym.category != "proc":
            raise Exception(
                f"'{node.name}' não é um procedimento declarado no escopo atual."
            )

        # 2. Validar quantidade de argumentos
        if len(node.args) != len(sym.params):
            raise Exception(
                f"O procedimento '{node.name}' espera {len(sym.params)} argumento(s), "
                f"mas recebeu {len(node.args)}."
            )

        # 3. Validar tipos dos argumentos
        for arg_node, expected_type in zip(node.args, sym.params):
            arg_type = self.analyze(arg_node)
            if arg_type != expected_type:
                raise Exception(
                    f"Tipo inválido no argumento do procedimento '{node.name}': "
                    f"esperado {expected_type}, recebeu {arg_type}."
                )
