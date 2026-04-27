class ASTNode:
    def to_dict(self):
        raise NotImplementedError

class ProgramNode(ASTNode):
    def __init__(self, declarations):
        self.declarations = declarations

    def to_dict(self):
        return {
            "type": "Program",
            "declarations": [d.to_dict() for d in self.declarations]
        }

class FunctionDeclNode(ASTNode):
    def __init__(self, return_type, name, params, body, line, column):
        self.return_type = return_type
        self.name = name
        self.params = params  # List of dicts: {'type': str, 'name': str}
        self.body = body      # List of statements
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "FunctionDeclaration",
            "return_type": self.return_type,
            "name": self.name,
            "parameters": self.params,
            "body": [s.to_dict() for s in self.body]
        }

class FunctionCallNode(ASTNode):
    def __init__(self, name, args, line, column):
        self.name = name
        self.args = args # List of expression nodes
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "FunctionCall",
            "name": self.name,
            "arguments": [a.to_dict() for a in self.args]
        }

class ReturnNode(ASTNode):
    def __init__(self, value, line, column):
        self.value = value # Expression node or None
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "Return",
            "value": self.value.to_dict() if self.value else None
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
    def __init__(self, expression, is_string, line, column):
        self.expression = expression
        self.is_string = is_string
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": "Print",
            "is_string": self.is_string,
            "expression": self.expression.to_dict() if self.expression else None
        }
