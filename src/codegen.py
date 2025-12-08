class CodeGenerator:
    OP_MAP = {
        "+": "ADDD",
        "-": "SUBT",
        "*": "MULT",
        "div": "DIVI",
        "and": "LAND",
        "or": "LORR",
        "=": "EQUA",
        "<>": "DIFF",
        "<": "LESS",
        "<=": "LEQU",
        ">": "GRTR",
        ">=": "GEQU",
    }

    def __init__(self, symbol_table):
        self.table = symbol_table  # mesma tabela usada pelo semântico
        self.code = []  # lista de strings
        self.label_count = 0

    # principal
    def generate(self, program_node):
        self.visit(program_node)
        return "\n".join(self.code)

    # utilitários
    def emit(self, instr):
        self.code.append(f"    {instr}")

    def emit_label(self, label):
        self.code.append(f"{label}: NOOP")

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    # visitor
    def visit(self, node):
        method_name = "visit_" + node.__class__.__name__
        method = getattr(self, method_name, self.generic_visit)
        return method(node)

    # tratamento genérico para nós sem método específico
    def generic_visit(self, node):
        raise Exception(
            f"Geração de código não implementada para {node.__class__.__name__}"
        )

    # métodos visit para cada tipo de nó
    def visit_Program(self, node):
        # ponto de entrada do MEPA
        self.emit("MAIN")

        num_globals = 0
        if hasattr(self.table, "_scope_locals"):
            num_globals = self.table._scope_locals.get(0, 0)
        else:
            if node.block.var_decls:
                for decl in node.block.var_decls:
                    num_globals += len(decl.identifiers)

        if num_globals > 0:
            self.emit(f"ALOC {num_globals}")

        # bloco principal
        self.visit(node.block)

        self.emit("STOP")

    def visit_Block(self, node):
        # apenas gera o comando composto principal
        self.visit(node.compound)

    def visit_Compound(self, node):
        for cmd in node.commands:
            self.visit(cmd)

    def visit_Number(self, node):
        self.emit(f"LDCT {node.value}")

    def visit_BooleanLiteral(self, node):
        v = 1 if node.value else 0
        self.emit(f"LDCT {v}")

    def visit_Variable(self, node):
        sym = self.table.lookup(node.name)
        if not sym:
            raise Exception(f"Variável '{node.name}' sem símbolo na geração de código.")
        if sym.level is None or sym.offset is None:
            raise Exception(f"Variável '{node.name}' sem level/offset anotados.")
        self.emit(f"LDVL {sym.level},{sym.offset}")

    def visit_UnaryOp(self, node):
        self.visit(node.expr)
        if node.op == "-":
            self.emit("NEGT")
        elif node.op == "not":
            self.emit("LNOT")
        else:
            raise Exception(f"Operador unário desconhecido: {node.op}")

    def visit_BinaryOp(self, node):
        # avalia esquerda, depois direita
        self.visit(node.left)
        self.visit(node.right)

        op = node.op
        instr = self.OP_MAP.get(op)
        if not instr:
            raise Exception(f"Operador binário sem mapeamento MEPA: {op}")
        self.emit(instr)

    def visit_Assignment(self, node):
        # RHS
        self.visit(node.expr)

        # LHS
        sym = self.table.lookup(node.identifier)
        if not sym:
            raise Exception(
                f"Variável '{node.identifier}' não encontrada na geração de código."
            )

        if sym.level is None or sym.offset is None:
            raise Exception(f"Variável '{node.identifier}' sem level/offset.")

        self.emit(f"STVL {sym.level},{sym.offset}")

    def visit_If(self, node):
        else_label = self.new_label()
        end_label = self.new_label()

        # condição
        self.visit(node.condition)
        self.emit(f"JMPF {else_label}")

        # then
        self.visit(node.then_branch)
        self.emit(f"JUMP {end_label}")

        # else (pode ser None)
        self.emit_label(else_label)
        if node.else_branch:
            self.visit(node.else_branch)

        self.emit_label(end_label)

    def visit_While(self, node):
        start_label = self.new_label()
        end_label = self.new_label()

        self.emit_label(start_label)

        # condição
        self.visit(node.condition)
        self.emit(f"JMPF {end_label}")

        # corpo
        self.visit(node.body)

        # volta pro início
        self.emit(f"JUMP {start_label}")

        self.emit_label(end_label)

    def visit_Read(self, node):
        for ident in node.ids:
            sym = self.table.lookup(ident)
            if not sym:
                raise Exception(
                    f"Variável '{ident}' não encontrada na geração de READ."
                )
            if sym.level is None or sym.offset is None:
                raise Exception(f"Variável '{ident}' sem level/offset para READ.")

            self.emit("READ")
            self.emit(f"STVL {sym.level},{sym.offset}")

    def visit_Write(self, node):
        for expr in node.exprs:
            self.visit(expr)  # deixa valor no topo da pilha
            self.emit("PRNT")

    # TODO subrotinas ainda não implementadas
