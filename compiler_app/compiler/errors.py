class CompilerError(Exception):
    def __init__(self, message, line=None, column=None, phase=None):
        self.message = message
        self.line = line
        self.column = column
        self.phase = phase
        super().__init__(self.message)

    def to_dict(self):
        return {
            "message": self.message,
            "line": self.line,
            "column": self.column,
            "phase": self.phase
        }
