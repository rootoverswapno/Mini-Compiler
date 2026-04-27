import copy

class Optimizer:
    def __init__(self, tac):
        self.tac = copy.deepcopy(tac)

    def optimize(self):
        # Apply Constant Folding and Propagation in a simple pass
        changed = True
        while changed:
            changed = False
            constants = {} # var/temp -> value
            new_tac = []
            
            for instr in self.tac:
                op = instr['op']
                arg1 = instr['arg1']
                arg2 = instr['arg2']
                result = instr['result']
                
                # Replace args with constants if available
                if arg1 in constants: arg1 = constants[arg1]
                if arg2 in constants: arg2 = constants[arg2]
                
                # Constant Folding
                if op in ('+', '-', '*', '/') and self.is_num(arg1) and self.is_num(arg2):
                    val = self.eval_binop(op, arg1, arg2)
                    constants[result] = str(val)
                    new_tac.append({'op': '=', 'arg1': str(val), 'arg2': None, 'result': result})
                    changed = True
                    continue
                
                # Constant Propagation for assignment
                if op == '=' and self.is_num(arg1):
                    constants[result] = arg1
                    new_tac.append({'op': '=', 'arg1': arg1, 'arg2': None, 'result': result})
                    continue

                # If it's a label or jump, clear constants because control flow changed
                if op in ('LABEL', 'GOTO') or op.startswith('IF'):
                    constants = {}
                
                new_tac.append({'op': op, 'arg1': arg1, 'arg2': arg2, 'result': result})
            
            if len(new_tac) != len(self.tac): changed = True
            self.tac = new_tac
            if not changed: break # Simplistic one-pass or until no change

        return self.tac

    def is_num(self, s):
        if s is None: return False
        try:
            float(s)
            return True
        except ValueError:
            return False

    def eval_binop(self, op, a, b):
        a, b = float(a), float(b)
        if op == '+': return a + b
        if op == '-': return a - b
        if op == '*': return a * b
        if op == '/': return a / b if b != 0 else 0
        return 0
