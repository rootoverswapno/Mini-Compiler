import re
from .errors import CompilerError

class Token:
    def __init__(self, type, value, line, column):
        self.type = type
        self.value = value
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            "type": self.type,
            "value": self.value,
            "line": self.line,
            "column": self.column
        }

class Lexer:
    TOKEN_TYPES = [
        ('COMMENT', r'//.*'),
        ('INT_TYPE', r'\bint\b'),
        ('FLOAT_TYPE', r'\bfloat\b'),
        ('IF', r'\bif\b'),
        ('ELSE', r'\belse\b'),
        ('WHILE', r'\bwhile\b'),
        ('PRINT', r'\bprint\b'),
        ('FLOAT_CONST', r'\d+\.\d+'),
        ('INT_CONST', r'\d+'),
        ('ID', r'[a-zA-Z_][a-zA-Z0-9_]*'),
        ('LE', r'<='),
        ('GE', r'>='),
        ('EQ', r'=='),
        ('NE', r'!='),
        ('LT', r'<'),
        ('GT', r'>'),
        ('ASSIGN', r'='),
        ('PLUS', r'\+'),
        ('MINUS', r'-'),
        ('STAR', r'\*'),
        ('SLASH', r'/'),
        ('LPAREN', r'\('),
        ('RPAREN', r'\)'),
        ('LBRACE', r'\{'),
        ('RBRACE', r'\}'),
        ('SEMICOLON', r';'),
        ('WHITESPACE', r'[ \t]+'),
        ('NEWLINE', r'\n'),
    ]

    def __init__(self, source_code):
        self.source_code = source_code
        self.tokens = []
        self.errors = []

    def tokenize(self):
        line_num = 1
        line_start = 0
        pos = 0
        
        while pos < len(self.source_code):
            match = None
            for token_type, pattern in self.TOKEN_TYPES:
                regex = re.compile(pattern)
                match = regex.match(self.source_code, pos)
                if match:
                    value = match.group(0)
                    if token_type == 'NEWLINE':
                        line_num += 1
                        line_start = pos + len(value)
                    elif token_type == 'WHITESPACE' or token_type == 'COMMENT':
                        pass
                    else:
                        column = pos - line_start + 1
                        self.tokens.append(Token(token_type, value, line_num, column))
                    pos += len(value)
                    break
            
            if not match:
                column = pos - line_start + 1
                char = self.source_code[pos]
                raise CompilerError(f"Unexpected character: '{char}'", line_num, column, "lexical")
        
        return self.tokens
