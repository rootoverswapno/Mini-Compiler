from .ast_nodes import *
from .errors import CompilerError

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = {}  # name -> {'type': type, 'line': line}
        self.errors = []

    def analyze(self, node):
        if isinstance(node, ProgramNode):
            for stmt in node.statements:
                self.analyze(stmt)
        elif isinstance(node, VarDeclNode):
            if node.var_name in self.symbol_table:
                raise CompilerError(f"Variable '{node.var_name}' already declared", node.line, node.column, "semantic")
            self.symbol_table[node.var_name] = {'type': node.var_type, 'line': node.line, 'column': node.column}
        elif isinstance(node, AssignNode):
            if node.var_name not in self.symbol_table:
                raise CompilerError(f"Variable '{node.var_name}' not declared", node.line, node.column, "semantic")
            self.analyze(node.expression)
        elif isinstance(node, BinaryOpNode):
            self.analyze(node.left)
            self.analyze(node.right)
        elif isinstance(node, IdentifierNode):
            if node.name not in self.symbol_table:
                raise CompilerError(f"Variable '{node.name}' not declared", node.line, node.column, "semantic")
        elif isinstance(node, IfNode):
            self.analyze(node.condition)
            for stmt in node.then_block:
                self.analyze(stmt)
            for stmt in node.else_block:
                self.analyze(stmt)
        elif isinstance(node, WhileNode):
            self.analyze(node.condition)
            for stmt in node.body:
                self.analyze(stmt)
        elif isinstance(node, PrintNode):
            self.analyze(node.expression)

    def get_symbol_table_list(self):
        return [{"name": name, "type": info['type'], "line": info['line'], "column": info['column']} 
                for name, info in self.symbol_table.items()]
