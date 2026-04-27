from .ast_nodes import *
from .errors import CompilerError

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self, offset=0):
        if self.pos + offset >= len(self.tokens):
            return None
        return self.tokens[self.pos + offset]

    def consume(self, expected_type=None):
        token = self.peek()
        if not token:
            raise CompilerError("Unexpected end of input", phase="syntax")
        if expected_type and token.type != expected_type:
            raise CompilerError(f"Expected {expected_type}, got {token.type}", token.line, token.column, "syntax")
        self.pos += 1
        return token

    def match(self, token_type):
        token = self.peek()
        if token and token.type == token_type:
            self.pos += 1
            return token
        return None

    def parse(self):
        statements = []
        while self.peek():
            statements.append(self.statement())
        return ProgramNode(statements)

    def statement(self):
        token = self.peek()
        if not token:
            raise CompilerError("Expected statement", phase="syntax")

        if token.type in ('INT_TYPE', 'FLOAT_TYPE'):
            return self.declaration()
        elif token.type == 'ID':
            return self.assignment()
        elif token.type == 'IF':
            return self.if_statement()
        elif token.type == 'WHILE':
            return self.while_statement()
        elif token.type == 'PRINT':
            return self.print_statement()
        else:
            raise CompilerError(f"Unexpected token: {token.value}", token.line, token.column, "syntax")

    def declaration(self):
        type_token = self.consume()
        name_token = self.consume('ID')
        self.consume('SEMICOLON')
        return VarDeclNode(type_token.value, name_token.value, type_token.line, type_token.column)

    def assignment(self):
        name_token = self.consume('ID')
        self.consume('ASSIGN')
        expr = self.expression()
        self.consume('SEMICOLON')
        return AssignNode(name_token.value, expr, name_token.line, name_token.column)

    def if_statement(self):
        if_token = self.consume('IF')
        self.consume('LPAREN')
        condition = self.expression()
        self.consume('RPAREN')
        
        self.consume('LBRACE')
        then_block = []
        while self.peek() and self.peek().type != 'RBRACE':
            then_block.append(self.statement())
        self.consume('RBRACE')
        
        else_block = []
        if self.match('ELSE'):
            self.consume('LBRACE')
            while self.peek() and self.peek().type != 'RBRACE':
                else_block.append(self.statement())
            self.consume('RBRACE')
            
        return IfNode(condition, then_block, else_block, if_token.line, if_token.column)

    def while_statement(self):
        while_token = self.consume('WHILE')
        self.consume('LPAREN')
        condition = self.expression()
        self.consume('RPAREN')
        
        self.consume('LBRACE')
        body = []
        while self.peek() and self.peek().type != 'RBRACE':
            body.append(self.statement())
        self.consume('RBRACE')
        
        return WhileNode(condition, body, while_token.line, while_token.column)

    def print_statement(self):
        print_token = self.consume('PRINT')
        self.consume('LPAREN')
        expr = self.expression()
        self.consume('RPAREN')
        self.consume('SEMICOLON')
        return PrintNode(expr, print_token.line, print_token.column)

    def expression(self):
        return self.relational_expression()

    def relational_expression(self):
        node = self.arithmetic_expression()
        while self.peek() and self.peek().type in ('LT', 'GT', 'LE', 'GE', 'EQ', 'NE'):
            op_token = self.consume()
            right = self.arithmetic_expression()
            node = BinaryOpNode(node, op_token.value, right, op_token.line, op_token.column)
        return node

    def arithmetic_expression(self):
        node = self.term()
        while self.peek() and self.peek().type in ('PLUS', 'MINUS'):
            op_token = self.consume()
            right = self.term()
            node = BinaryOpNode(node, op_token.value, right, op_token.line, op_token.column)
        return node

    def term(self):
        node = self.factor()
        while self.peek() and self.peek().type in ('STAR', 'SLASH'):
            op_token = self.consume()
            right = self.factor()
            node = BinaryOpNode(node, op_token.value, right, op_token.line, op_token.column)
        return node

    def factor(self):
        token = self.peek()
        if not token:
            raise CompilerError("Expected factor", phase="syntax")
            
        if token.type == 'INT_CONST':
            self.consume()
            return LiteralNode(int(token.value), 'int', token.line, token.column)
        elif token.type == 'FLOAT_CONST':
            self.consume()
            return LiteralNode(float(token.value), 'float', token.line, token.column)
        elif token.type == 'ID':
            self.consume()
            return IdentifierNode(token.value, token.line, token.column)
        elif token.type == 'LPAREN':
            self.consume('LPAREN')
            node = self.expression()
            self.consume('RPAREN')
            return node
        else:
            raise CompilerError(f"Unexpected token in factor: {token.value}", token.line, token.column, "syntax")
