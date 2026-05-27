"""
markdoc  –  Compilador del lenguaje MarkDoc
Exporta la interfaz principal del compilador.
"""

from .compiler import Compiler, CompilationResult
from .lexer    import Lexer, LexerError
from .parser   import Parser, ParseError
from .semantic import SemanticAnalyzer, SemanticError
from .ir       import IRGenerator
from .codegen  import CodeGenerator
from .tokens   import Token, TT

__all__ = [
    "Compiler", "CompilationResult",
    "Lexer", "LexerError",
    "Parser", "ParseError",
    "SemanticAnalyzer", "SemanticError",
    "IRGenerator", "CodeGenerator",
    "Token", "TT",
]

__version__ = "1.0.0"
__author__  = "Proyecto Final – Compiladores"
