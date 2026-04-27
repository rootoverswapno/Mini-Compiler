class ASTNode:
    def to_dict(self):
        raise NotImplementedError

class ProgramNode(ASTNode):
    def __init__(self, statements):
        self.statements = statements

    def to_dict(self):
        return {
            "type": "Program",
            "statements": [s.to_dict() for s in self.statements]
        }

class VarDeclNode(ASTNode):
    def __init__(self, var_type, var_name, line, column):
        self.var_type = var_type
        self.var_name = var_name
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "VarDecl",
            "var_type": self.var_type,
            "var_name": self.var_name
        }

class AssignNode(ASTNode):
    def __init__(self, var_name, expression, line, column):
        self.var_name = var_name
        self.expression = expression
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "Assignment",
            "var_name": self.var_name,
            "expression": self.expression.to_dict()
        }

class BinaryOpNode(ASTNode):
    def __init__(self, left, op, right, line, column):
        self.left = left
        self.op = op
        self.right = right
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "BinaryOp",
            "left": self.left.to_dict(),
            "op": self.op,
            "right": self.right.to_dict()
        }

class LiteralNode(ASTNode):
    def __init__(self, value, data_type, line, column):
        self.value = value
        self.data_type = data_type
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "Literal",
            "value": self.value,
            "data_type": self.data_type
        }

class IdentifierNode(ASTNode):
    def __init__(self, name, line, column):
        self.name = name
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "Identifier",
            "name": self.name
        }

class IfNode(ASTNode):
    def __init__(self, condition, then_block, else_block, line, column):
        self.condition = condition
        self.then_block = then_block
        self.else_block = else_block
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "IfStatement",
            "condition": self.condition.to_dict(),
            "then_block": [s.to_dict() for s in self.then_block],
            "else_block": [s.to_dict() for s in self.else_block] if self.else_block else None
        }

class WhileNode(ASTNode):
    def __init__(self, condition, body, line, column):
        self.condition = condition
        self.body = body
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "WhileLoop",
            "condition": self.condition.to_dict(),
            "body": [s.to_dict() for s in self.body]
        }

class PrintNode(ASTNode):
    def __init__(self, expression, line, column):
        self.expression = expression
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "Print",
            "expression": self.expression.to_dict()
        }
