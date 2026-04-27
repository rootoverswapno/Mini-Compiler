class CodeGenerator:
    def __init__(self, tac):
        self.tac = tac
        self.assembly = []

    def generate(self):
        for instr in self.tac:
            op = instr['op']
            arg1 = instr['arg1']
            arg2 = instr['arg2']
            result = instr['result']

            if op == '=':
                self.assembly.append(f"LOAD {arg1}")
                self.assembly.append(f"STORE {result}")
            elif op in ('+', '-', '*', '/'):
                self.assembly.append(f"LOAD {arg1}")
                mnemonic = self.get_mnemonic(op)
                self.assembly.append(f"{mnemonic} {arg2}")
                self.assembly.append(f"STORE {result}")
            elif op == 'PRINT':
                self.assembly.append(f"LOAD {arg1}")
                self.assembly.append(f"PRINT")
            elif op == 'LABEL':
                self.assembly.append(f"{result}:")
            elif op == 'GOTO':
                self.assembly.append(f"JMP {result}")
            elif op.startswith('IF'):
                relop = op.split(' ')[1]
                self.assembly.append(f"LOAD {arg1}")
                self.assembly.append(f"CMP {arg2}")
                jmp_instr = self.get_jump_instr(relop)
                self.assembly.append(f"{jmp_instr} {result}")

        return self.assembly

    def get_mnemonic(self, op):
        return {
            '+': 'ADD',
            '-': 'SUB',
            '*': 'MUL',
            '/': 'DIV'
        }.get(op, 'UNKNOWN')

    def get_jump_instr(self, relop):
        return {
            '<': 'JLT',
            '>': 'JGT',
            '<=': 'JLE',
            '>=': 'JGE',
            '==': 'JEQ',
            '!=': 'JNE'
        }.get(relop, 'JMP')
