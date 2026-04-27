from .ast_nodes import *
from .errors import CompilerError

class SemanticAnalyzer:
    def __init__(self):
        self.scopes = [{}]  # Stack of symbol tables
        self.all_symbols = [] # For visualization

        # Built-in functions
        self.declare_global('print', 'void', 'function', 0)
        self.declare_global('printf', 'void', 'function', 0)

    def declare_global(self, name, var_type, kind, line):
        self.scopes[0][name] = {'type': var_type, 'kind': kind, 'line': line}
        self.all_symbols.append({"name": name, "type": var_type, "scope": "Global", "line": line})

    def enter_scope(self):
        self.scopes.append({})

    def exit_scope(self):
        self.scopes.pop()

    def declare(self, name, var_type, kind, line, column):
        if name in self.scopes[-1]:
            raise CompilerError(f"'{name}' already declared in this scope", line, column, "semantic")
        self.scopes[-1][name] = {'type': var_type, 'kind': kind, 'line': line}
        scope_name = "Global" if len(self.scopes) == 1 else f"Local (Level {len(self.scopes)-1})"
        self.all_symbols.append({"name": name, "type": var_type, "scope": scope_name, "line": line})

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def analyze(self, node):
        if isinstance(node, ProgramNode):
            for decl in node.declarations:
                self.analyze(decl)
        
        elif isinstance(node, FunctionDeclNode):
            self.declare(node.name, node.return_type, 'function', node.line, node.column)
            self.enter_scope()
            for param in node.params:
                self.declare(param['name'], param['type'], 'parameter', node.line, node.column)
            for stmt in node.body:
                self.analyze(stmt)
            self.exit_scope()

        elif isinstance(node, VarDeclNode):
            self.declare(node.var_name, node.var_type, 'variable', node.line, node.column)

        elif isinstance(node, AssignNode):
            symbol = self.lookup(node.var_name)
            if not symbol:
                raise CompilerError(f"Variable '{node.var_name}' not declared", node.line, node.column, "semantic")
            self.analyze(node.expression)

        elif isinstance(node, FunctionCallNode):
            symbol = self.lookup(node.name)
            if not symbol:
                raise CompilerError(f"Function '{node.name}' not declared", node.line, node.column, "semantic")
            if symbol['kind'] != 'function':
                raise CompilerError(f"'{node.name}' is not a function", node.line, node.column, "semantic")
            for arg in node.args:
                self.analyze(arg)

        elif isinstance(node, ReturnNode):
            if node.value:
                self.analyze(node.value)

        elif isinstance(node, BinaryOpNode):
            self.analyze(node.left)
            self.analyze(node.right)

        elif isinstance(node, IdentifierNode):
            symbol = self.lookup(node.name)
            if not symbol:
                raise CompilerError(f"Variable '{node.name}' not declared", node.line, node.column, "semantic")

        elif isinstance(node, IfNode):
            self.analyze(node.condition)
            self.enter_scope()
            for stmt in node.then_block:
                self.analyze(stmt)
            self.exit_scope()
            if node.else_block:
                self.enter_scope()
                for stmt in node.else_block:
                    self.analyze(stmt)
                self.exit_scope()

        elif isinstance(node, WhileNode):
            self.analyze(node.condition)
            self.enter_scope()
            for stmt in node.body:
                self.analyze(stmt)
            self.exit_scope()

        elif isinstance(node, PrintNode):
            if node.expression:
                self.analyze(node.expression)

    def get_symbol_table_list(self):
        return self.all_symbols
