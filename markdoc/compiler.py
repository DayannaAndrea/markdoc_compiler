"""
compiler.py = Orquestador principal del Compilador MarkDoc
"""

from __future__ import annotations
import time
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

from .lexer     import Lexer,          LexerError
from .parser    import Parser,         ParseError
from .semantic  import SemanticAnalyzer, SemanticError, SemanticWarning
from .ir        import IRGenerator
from .codegen   import CodeGenerator
from .tokens    import Token


@dataclass
class CompilationResult:
    """Resultado completo de la compilación."""
    # Éxito / error
    success:    bool              = False
    error:      Optional[str]     = None
    error_phase: Optional[str]    = None

    # Artefactos de cada fase
    tokens:    List[Token]        = field(default_factory=list)
    ast_tree:  str                = ""          # representación textual del AST
    warnings:  List[str]          = field(default_factory=list)
    ir:        Dict[str, Any]     = field(default_factory=dict)
    html:      str                = ""

    # Métricas
    token_count:  int   = 0
    elapsed_ms:   float = 0.0
    source_lines: int   = 0


class Compiler:
    """
    Compilador completo de MarkDoc → HTML.

    Uso básico:
        compiler = Compiler()
        result   = compiler.compile(source_code)
        if result.success:
            print(result.html)
        else:
            print("Error:", result.error)
    """

    def __init__(self, *, verbose: bool = False):
        self.verbose = verbose

    # Compilación principal 

    def compile(self, source: str) -> CompilationResult:
        result = CompilationResult(source_lines=source.count("\n") + 1)
        t0 = time.perf_counter()

        try:
            # Fase 1: Lexer 
            self._log("- Fase 1: Análisis Léxico (Lexer)")
            lexer        = Lexer(source)
            tokens       = lexer.tokenize()
            result.tokens      = tokens
            result.token_count = len(tokens)
            self._log(f"  OK!! {len(tokens)} tokens generados")

            # Fase 2: Parser 
            self._log("- Fase 2: Análisis Sintáctico (Parser)")
            parser       = Parser(tokens)
            ast          = parser.parse()
            result.ast_tree = ast.tree()
            self._log("  OK!! AST construido")

            # Fase 3: Semántica
            self._log("- Fase 3: Análisis Semántico")
            analyzer     = SemanticAnalyzer(ast)
            validated_ast = analyzer.analyze()
            result.warnings = [str(w) for w in analyzer.warnings]
            self._log(f"  OK!! Semántica = {len(result.warnings)} advertencias")

            # ── Fase 4: IR 
            self._log("- Fase 4: Generación de IR")
            irgen        = IRGenerator(validated_ast)
            ir           = irgen.generate()
            result.ir    = ir
            self._log(f"  OK!! IR generada = {len(ir.get('body', []))} nodos de alto nivel")

            # ── Fase 5: Generación de HTML
            self._log("- Fase 5: Generación de Código HTML")
            codegen      = CodeGenerator(ir)
            html         = codegen.generate()
            result.html  = html
            self._log(f"  OK!! HTML generado = {len(html)} caracteres")

            result.success = True

        except LexerError as e:
            result.error       = str(e)
            result.error_phase = "Léxico"
        except ParseError as e:
            result.error       = str(e)
            result.error_phase = "Sintáctico"
        except SemanticError as e:
            result.error       = str(e)
            result.error_phase = "Semántico"
        except Exception as e:
            result.error       = f"Error interno: {e}"
            result.error_phase = "Interno"

        result.elapsed_ms = (time.perf_counter() - t0) * 1000
        return result

    # Helpers 

    def _log(self, msg: str):
        if self.verbose:
            print(msg)

    # Método de conveniencia: tokens solamente

    def tokenize_only(self, source: str) -> List[Token]:
        return Lexer(source).tokenize()

    # Método de conveniencia: IR solamente

    def to_ir(self, source: str) -> Dict[str, Any]:
        tokens = Lexer(source).tokenize()
        ast    = Parser(tokens).parse()
        SemanticAnalyzer(ast).analyze()
        return IRGenerator(ast).generate()
