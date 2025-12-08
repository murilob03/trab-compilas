# symbol_table.py


class Symbol:
    def __init__(self, name, category, typ=None, params=None, level=0, scope_id=0, offset=0):
        self.name = name
        self.category = category  # "var", "param", "func", "proc", "program"
        self.type = typ  # "integer", "boolean", tipo de retorno...
        self.params = params or []  # lista de tipos dos parâmetros, se houver
        self.level = level  # nível de escopo (0 = global, 1 = subrotina, ...)
        self.scope_id = scope_id  # id único do escopo onde foi declarado
        self.offset = offset  # para alocação de memória (se aplicável)

    def __repr__(self):
        return (
            f"Symbol(name={self.name!r}, cat={self.category!r}, "
            f"type={self.type!r}, level={self.level}, "
            f"scope_id={self.scope_id}, params={self.params},"
            f"offset={self.offset})"
        )


class SymbolTable:
    def __init__(self):
        # nome -> lista de símbolos (um por escopo em que esse nome foi declarado)
        self._symbols = {}

        # escopos: scope_id -> { "parent": parent_scope_id, "level": level }
        self._scopes = {}

        # escopo global: id 0, sem pai, nível 0
        self.current_scope_id = 0
        self.current_level = 0
        self._next_scope_id = 1  # para gerar novos escopos
        self._scope_locals = {0: 0}
        self._scopes[0] = {"parent": None, "level": 0}

    # ---------------------------------------------------
    # ESCOPOS
    # ---------------------------------------------------
    def enter_scope(self):
        """Cria um novo escopo filho e inicializa contador de offsets."""
        new_id = self._next_scope_id
        self._next_scope_id += 1

        # cria metadados do novo escopo
        self._scopes[new_id] = {
            "parent": self.current_scope_id,
            "level": self.current_level + 1,
        }

        # entra no escopo
        self.current_scope_id = new_id
        self.current_level = self._scopes[new_id]["level"]

        # *** INICIALIZA OFFSET DO NOVO ESCOPO ***
        self._scope_locals[new_id] = 0


    def leave_scope(self):
        """Sai do escopo atual e volta para o escopo pai."""
        parent = self._scopes[self.current_scope_id]["parent"]
        if parent is None:
            raise RuntimeError("Tentando sair do escopo global (não pode).")

        self.current_scope_id = parent
        self.current_level = self._scopes[parent]["level"]

    # ---------------------------------------------------
    # DECLARAÇÃO
    # ---------------------------------------------------
    def declare(self, symbol: Symbol):
        """
        Declara um símbolo no escopo atual.
        Se já existir símbolo com o mesmo nome e scope_id, gera aviso e ignora.
        """
        name = symbol.name
        if name not in self._symbols:
            self._symbols[name] = [symbol]
            return True

        # verifica se já existe no mesmo escopo
        for sym in self._symbols[name]:
            if sym.scope_id == symbol.scope_id:
                print(
                    f"[AVISO] Identificador '{name}' já declarado "
                    f"no escopo {symbol.scope_id} (nível {symbol.level}). "
                    f"Ignorando nova declaração."
                )
                return False

        self._symbols[name].append(symbol)
        return True

    # ---------------------------------------------------
    # CONSULTA (lookup)
    # ---------------------------------------------------
    def lookup(self, name: str):
        """
        Busca o símbolo visível mais interno para 'name', considerando:
         - escopo atual
         - ancestrais na cadeia de escopos
        """
        if name not in self._symbols:
            return None

        # conjunto de escopos visíveis a partir do escopo atual
        visible_scopes = set()
        sid = self.current_scope_id
        while sid is not None:
            visible_scopes.add(sid)
            sid = self._scopes[sid]["parent"]

        # entre os símbolos com esse nome, pega o de maior nível
        best = None
        for sym in self._symbols[name]:
            if sym.scope_id in visible_scopes:
                if best is None or sym.level > best.level:
                    best = sym

        return best

    def lookup_current_scope(self, name):
        """
        Busca apenas no escopo ATUAL (scope_id atual).
        Retorna o símbolo se existir, ou None caso contrário.
        """
        if name not in self._symbols:
            return None

        current_sid = self.current_scope_id

        for sym in self._symbols[name]:
            if sym.scope_id == current_sid:
                return sym

        return None

    # ---------------------------------------------------
    # DEPURAÇÃO
    # ---------------------------------------------------
    def dump(self):
        print("==== TABELA DE SÍMBOLOS ====")
        for name, lst in self._symbols.items():
            for sym in lst:
                print(sym)
        print("==== ESCOPO ATUAL ====")
        print(f"scope_id = {self.current_scope_id}, level = {self.current_level}")
        print("============================")
