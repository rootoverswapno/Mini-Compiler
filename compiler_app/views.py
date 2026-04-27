import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .compiler.lexer import Lexer
from .compiler.parser import Parser
from .compiler.semantic import SemanticAnalyzer
from .compiler.intermediate import TACGenerator
from .compiler.optimizer import Optimizer
from .compiler.codegen import CodeGenerator
from .compiler.errors import CompilerError

def index(request):
    return render(request, 'compiler_app/index.html')

@csrf_exempt
def compile_code(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            source_code = data.get('source_code', '')
            
            phases = {}
            errors = []
            
            # 1. Lexical Analysis
            try:
                lexer = Lexer(source_code)
                tokens = lexer.tokenize()
                phases['lexical'] = {
                    'status': 'passed',
                    'tokens': [t.to_dict() for t in tokens]
                }
            except CompilerError as e:
                return JsonResponse({
                    'success': False,
                    'failed_phase': 'lexical',
                    'errors': [e.to_dict()],
                    'phases': {}
                })

            # 2. Syntax Analysis
            try:
                parser = Parser(tokens)
                ast = parser.parse()
                phases['syntax'] = {
                    'status': 'passed',
                    'ast': ast.to_dict()
                }
            except CompilerError as e:
                return JsonResponse({
                    'success': False,
                    'failed_phase': 'syntax',
                    'errors': [e.to_dict()],
                    'phases': phases
                })

            # 3. Semantic Analysis
            try:
                semantic = SemanticAnalyzer()
                semantic.analyze(ast)
                phases['semantic'] = {
                    'status': 'passed',
                    'symbol_table': semantic.get_symbol_table_list()
                }
            except CompilerError as e:
                return JsonResponse({
                    'success': False,
                    'failed_phase': 'semantic',
                    'errors': [e.to_dict()],
                    'phases': phases
                })

            # 4. Intermediate Code Generation
            try:
                tac_gen = TACGenerator()
                tac_gen.generate(ast)
                tac = tac_gen.get_tac_list()
                phases['intermediate'] = {
                    'status': 'passed',
                    'tac': tac
                }
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'failed_phase': 'intermediate',
                    'errors': [{'message': str(e)}],
                    'phases': phases
                })

            # 5. Code Optimization
            try:
                optimizer = Optimizer(tac)
                optimized_tac = optimizer.optimize()
                phases['optimization'] = {
                    'status': 'passed',
                    'optimized_tac': optimized_tac
                }
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'failed_phase': 'optimization',
                    'errors': [{'message': str(e)}],
                    'phases': phases
                })

            # 6. Target Code Generation
            try:
                codegen = CodeGenerator(optimized_tac)
                assembly = codegen.generate()
                phases['code_generation'] = {
                    'status': 'passed',
                    'assembly': assembly
                }
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'failed_phase': 'code_generation',
                    'errors': [{'message': str(e)}],
                    'phases': phases
                })

            return JsonResponse({
                'success': True,
                'phases': phases,
                'errors': []
            })

        except Exception as e:
            return JsonResponse({
                'success': False,
                'errors': [{'message': f"Internal Server Error: {str(e)}"}]
            })
            
    return JsonResponse({'error': 'Invalid request'}, status=400)
