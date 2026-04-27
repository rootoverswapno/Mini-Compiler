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
        ('COMMENT_MULTI', r'/\*[\s\S]*?\*/'),
        ('COMMENT', r'//[^\n]*'),
        ('PREPROCESSOR', r'#[^\n]*'),
        ('STRING_CONST', r'"[^"\n]*"'),
        ('CHAR_CONST', r"'[^'\n]'"),
        ('INT_TYPE', r'\bint\b'),
        ('FLOAT_TYPE', r'\bfloat\b'),
        ('VOID_TYPE', r'\bvoid\b'),
        ('CHAR_TYPE', r'\bchar\b'),
        ('RETURN', r'\breturn\b'),
        ('IF', r'\bif\b'),
        ('ELSE', r'\belse\b'),
        ('WHILE', r'\bwhile\b'),
        ('FOR', r'\bfor\b'),
        ('PRINT', r'\bprintf?\b'), # Matches both 'print' and 'printf'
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
        ('MOD', r'%'),
        ('LPAREN', r'\('),
        ('RPAREN', r'\)'),
        ('LBRACE', r'\{'),
        ('RBRACE', r'\}'),
        ('LBRACKET', r'\['),
        ('RBRACKET', r'\]'),
        ('SEMICOLON', r';'),
        ('COMMA', r','),
        ('WHITESPACE', r'[ \t\r]+'),
        ('NEWLINE', r'\n'),
    ]

    def __init__(self, source_code):
        self.source_code = source_code
        self.tokens = []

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
                    elif token_type in ('WHITESPACE', 'COMMENT', 'COMMENT_MULTI'):
                        # Handle newlines inside multi-line comments
                        newlines = value.count('\n')
                        if newlines > 0:
                            line_num += newlines
                            line_start = pos + len(value) - value.rfind('\n') - 1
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
