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
        declarations = []
        while self.peek():
            if self.peek().type == 'PREPROCESSOR':
                self.consume()
                continue
            
            token = self.peek()
            if token.type in ('INT_TYPE', 'FLOAT_TYPE', 'VOID_TYPE', 'CHAR_TYPE'):
                declarations.append(self.top_level_decl())
            else:
                declarations.append(self.statement())
        return ProgramNode(declarations)

    def top_level_decl(self):
        type_token = self.consume()
        
        if not self.peek() or self.peek().type != 'ID':
             raise CompilerError("Expected identifier after type", type_token.line, type_token.column, "syntax")
             
        name_token = self.consume('ID')
        
        if self.match('LPAREN'):
            params = []
            if self.peek() and self.peek().type != 'RPAREN':
                params.append(self.param_decl())
                while self.match('COMMA'):
                    params.append(self.param_decl())
            self.consume('RPAREN')
            
            self.consume('LBRACE')
            body = []
            while self.peek() and self.peek().type != 'RBRACE':
                body.append(self.statement())
            self.consume('RBRACE')
            
            return FunctionDeclNode(type_token.value, name_token.value, params, body, type_token.line, type_token.column)
        else:
            self.consume('SEMICOLON')
            return VarDeclNode(type_token.value, name_token.value, type_token.line, type_token.column)

    def param_decl(self):
        type_token = self.consume()
        if type_token.type not in ('INT_TYPE', 'FLOAT_TYPE', 'VOID_TYPE', 'CHAR_TYPE'):
             raise CompilerError(f"Expected type in parameter, got {type_token.value}", type_token.line, type_token.column, "syntax")
        name_token = self.consume('ID')
        return {'type': type_token.value, 'name': name_token.value}

    def statement(self):
        token = self.peek()
        if not token:
            raise CompilerError("Expected statement", phase="syntax")

        if token.type in ('INT_TYPE', 'FLOAT_TYPE', 'VOID_TYPE', 'CHAR_TYPE'):
            return self.local_var_decl()
        elif token.type == 'ID':
            next_token = self.peek(1)
            if next_token and next_token.type == 'LPAREN':
                expr = self.expression()
                self.consume('SEMICOLON')
                return expr
            else:
                return self.assignment()
        elif token.type == 'IF':
            return self.if_statement()
        elif token.type == 'WHILE':
            return self.while_statement()
        elif token.type == 'RETURN':
            return self.return_statement()
        elif token.type == 'PRINT':
            return self.print_statement()
        else:
            raise CompilerError(f"Unexpected token: {token.value}", token.line, token.column, "syntax")

    def local_var_decl(self):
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

    def return_statement(self):
        ret_token = self.consume('RETURN')
        expr = None
        if self.peek() and self.peek().type != 'SEMICOLON':
            expr = self.expression()
        self.consume('SEMICOLON')
        return ReturnNode(expr, ret_token.line, ret_token.column)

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
        
        if self.peek() and self.peek().type == 'STRING_CONST':
            string_token = self.consume('STRING_CONST')
            if self.match('COMMA'):
                self.expression()
            self.consume('RPAREN')
            self.consume('SEMICOLON')
            return PrintNode(LiteralNode(string_token.value, 'string', string_token.line, string_token.column), True, print_token.line, print_token.column)
            
        expr = self.expression()
        self.consume('RPAREN')
        self.consume('SEMICOLON')
        return PrintNode(expr, False, print_token.line, print_token.column)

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
        while self.peek() and self.peek().type in ('STAR', 'SLASH', 'MOD'):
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
        elif token.type == 'CHAR_CONST':
            self.consume()
            return LiteralNode(token.value, 'char', token.line, token.column)
        elif token.type == 'ID':
            name_token = self.consume()
            if self.match('LPAREN'):
                args = []
                if self.peek() and self.peek().type != 'RPAREN':
                    args.append(self.expression())
                    while self.match('COMMA'):
                        args.append(self.expression())
                self.consume('RPAREN')
                return FunctionCallNode(name_token.value, args, name_token.line, name_token.column)
            return IdentifierNode(name_token.value, name_token.line, name_token.column)
        elif token.type == 'LPAREN':
            self.consume('LPAREN')
            node = self.expression()
            self.consume('RPAREN')
            return node
        elif token.type == 'MINUS':
            op = self.consume()
            right = self.factor()
            return BinaryOpNode(LiteralNode(0, 'int', op.line, op.column), '-', right, op.line, op.column)
        else:
            raise CompilerError(f"Unexpected token in factor: {token.value}", token.line, token.column, "syntax")
