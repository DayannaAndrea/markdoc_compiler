"""
tokens.py = Definición de tokens para el lenguaje MarkDoc
Fase 1 del compilador: Tipos de tokens y estructura Token
"""

from enum import Enum, auto
from dataclasses import dataclass


class TT(Enum):
    """Token Types – Tipos de tokens reconocidos por el Lexer."""

    # Directivas de bloque
    AT_PAGE   = "@page"
    AT_STYLE  = "@style"
    AT_PARA   = "@para"
    AT_LIST   = "@list"
    AT_OLIST  = "@olist"
    AT_TABLE  = "@table"
    AT_DIV    = "@div"
    AT_CODE   = "@code"
    AT_HR     = "@hr"

    # Directivas en línea (inline) 
    AT_BOLD   = "@bold"
    AT_ITALIC = "@italic"
    AT_LINK   = "@link"
    AT_IMG    = "@img"
    AT_SPAN   = "@span"

    # Encabezados
    H1 = "H1"
    H2 = "H2"
    H3 = "H3"

    # Símbolos estructurales
    LBRACE   = "{"
    RBRACE   = "}"
    LBRACKET = "["
    RBRACKET = "]"
    PIPE     = "|"
    DASH     = "-"
    EQUALS   = "="

    # Literales
    STRING   = "STRING"    # "texto entre comillas"
    TEXT     = "TEXT"      # texto libre
    IDENT    = "IDENT"     # identificador (clases, temas, lenguajes)
    NUMBER   = "NUMBER"    # 42, 3.14

    # Especiales
    COMMENT  = "COMMENT"
    NEWLINE  = "NEWLINE"
    EOF      = "EOF"

# Mapa de @palabra → tipo de token
DIRECTIVE_MAP: dict[str, TT] = {
    "@page":   TT.AT_PAGE,
    "@style":  TT.AT_STYLE,
    "@para":   TT.AT_PARA,
    "@list":   TT.AT_LIST,
    "@olist":  TT.AT_OLIST,
    "@table":  TT.AT_TABLE,
    "@div":    TT.AT_DIV,
    "@code":   TT.AT_CODE,
    "@hr":     TT.AT_HR,
    "@bold":   TT.AT_BOLD,
    "@italic": TT.AT_ITALIC,
    "@link":   TT.AT_LINK,
    "@img":    TT.AT_IMG,
    "@span":   TT.AT_SPAN,
}

@dataclass
class Token:
    """Unidad atómica producida por el Lexer."""
    type:  TT
    value: str
    line:  int
    col:   int

    def __repr__(self) -> str:
        return f"Token({self.type.name:12s} | {self.value!r:30s} | L{self.line}:C{self.col})"
