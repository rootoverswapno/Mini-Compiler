from .ast_nodes import *

class TACGenerator:
    def __init__(self):
        self.tac = []
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def emit(self, op, arg1, arg2, result):
        self.tac.append({"op": op, "arg1": arg1, "arg2": arg2, "result": result})

    def generate(self, node):
        if isinstance(node, ProgramNode):
            for stmt in node.statements:
                self.generate(stmt)
        elif isinstance(node, VarDeclNode):
            pass # No TAC for declarations usually, or could initialize
        elif isinstance(node, AssignNode):
            res = self.generate_expr(node.expression)
            self.emit('=', res, None, node.var_name)
        elif isinstance(node, PrintNode):
            res = self.generate_expr(node.expression)
            self.emit('PRINT', res, None, None)
        elif isinstance(node, IfNode):
            l_then = self.new_label()
            l_else = self.new_label()
            l_end = self.new_label()
            
            self.generate_cond(node.condition, l_then, l_else)
            
            self.emit('LABEL', None, None, l_then)
            for stmt in node.then_block:
                self.generate(stmt)
            self.emit('GOTO', None, None, l_end)
            
            self.emit('LABEL', None, None, l_else)
            if node.else_block:
                for stmt in node.else_block:
                    self.generate(stmt)
            self.emit('LABEL', None, None, l_end)
        elif isinstance(node, WhileNode):
            l_start = self.new_label()
            l_body = self.new_label()
            l_end = self.new_label()
            
            self.emit('LABEL', None, None, l_start)
            self.generate_cond(node.condition, l_body, l_end)
            
            self.emit('LABEL', None, None, l_body)
            for stmt in node.body:
                self.generate(stmt)
            self.emit('GOTO', None, None, l_start)
            self.emit('LABEL', None, None, l_end)

    def generate_expr(self, node):
        if isinstance(node, LiteralNode):
            return str(node.value)
        elif isinstance(node, IdentifierNode):
            return node.name
        elif isinstance(node, BinaryOpNode):
            l = self.generate_expr(node.left)
            r = self.generate_expr(node.right)
            res = self.new_temp()
            self.emit(node.op, l, r, res)
            return res

    def generate_cond(self, node, l_true, l_false):
        if isinstance(node, BinaryOpNode) and node.op in ('<', '>', '<=', '>=', '==', '!='):
            l = self.generate_expr(node.left)
            r = self.generate_expr(node.right)
            self.emit(f'IF {node.op}', l, r, l_true)
            self.emit('GOTO', None, None, l_false)
        else:
            # Fallback for simple values as conditions (0 is false, others true)
            res = self.generate_expr(node)
            self.emit('IF !=', res, '0', l_true)
            self.emit('GOTO', None, None, l_false)

    def get_tac_list(self):
        return self.tac
