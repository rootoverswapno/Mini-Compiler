class CodeGenerator:
    def __init__(self, tac):
        self.tac = tac
        self.assembly = []
        self.current_func = None

    def generate(self):
        self.assembly.append(".text")
        
        for instr in self.tac:
            op = instr['op']
            arg1 = instr['arg1']
            arg2 = instr['arg2']
            result = instr['result']

            if op == 'FUNC_BEGIN':
                self.current_func = result
                self.assembly.append(f"\n.globl {result}")
                self.assembly.append(f"{result}:")
                self.assembly.append("    PUSH BP")
                self.assembly.append("    MOV BP, SP")
            elif op == 'FUNC_END':
                self.assembly.append(f".L_END_{result}:")
                self.assembly.append("    MOV SP, BP")
                self.assembly.append("    POP BP")
                self.assembly.append("    RET")
            elif op == 'PARAM_DECL':
                pass # Handled by stack offset conceptually
            elif op == 'PARAM':
                self.assembly.append(f"    PUSH {result}")
            elif op == 'CALL':
                self.assembly.append(f"    CALL {arg1}")
                if int(arg2) > 0:
                    self.assembly.append(f"    ADD SP, {int(arg2) * 4}")
                self.assembly.append(f"    STORE {result}  ; Return value")
            elif op == 'RETURN':
                if arg1:
                    self.assembly.append(f"    LOAD {arg1}")
                    self.assembly.append("    STORE R0  ; R0 is return reg")
                if self.current_func:
                    self.assembly.append(f"    JMP .L_END_{self.current_func}")
                else:
                    self.assembly.append("    RET")
            elif op == '=':
                self.assembly.append(f"    LOAD {arg1}")
                self.assembly.append(f"    STORE {result}")
            elif op in ('+', '-', '*', '/'):
                self.assembly.append(f"    LOAD {arg1}")
                mnemonic = self.get_mnemonic(op)
                self.assembly.append(f"    {mnemonic} {arg2}")
                self.assembly.append(f"    STORE {result}")
            elif op == 'PRINT':
                self.assembly.append(f"    LOAD {arg1}")
                self.assembly.append(f"    PRINT")
            elif op == 'PRINT_STR':
                self.assembly.append(f"    PRINT_STR {arg1}")
            elif op == 'LABEL':
                self.assembly.append(f"{result}:")
            elif op == 'GOTO':
                self.assembly.append(f"    JMP {result}")
            elif op.startswith('IF'):
                relop = op.split(' ')[1]
                self.assembly.append(f"    LOAD {arg1}")
                self.assembly.append(f"    CMP {arg2}")
                jmp_instr = self.get_jump_instr(relop)
                self.assembly.append(f"    {jmp_instr} {result}")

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
