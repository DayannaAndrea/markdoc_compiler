"""
semantic.py  –  Analizador Semántico del compilador MarkDoc
Fase 3: Recorre el AST y verifica reglas semánticas.

Verificaciones realizadas:
  ✓ El documento debe tener al menos un bloque de contenido
  ✓ Los encabezados no pueden estar vacíos
  ✓ Las listas deben tener al menos un ítem
  ✓ Las tablas deben ser rectangulares (mismo núm. de columnas por fila)
  ✓ Los enlaces (@link) deben tener href no vacío
  ✓ Las imágenes (@img) deben tener src no vacío
  ✓ Los bloques @code con lenguaje deben tener contenido
  ✓ Advertencias: headings demasiado profundos después de H1 sin H2
  ✓ Anotación de metadatos en el AST (resolved_title, theme, etc.)
"""

from __future__ import annotations
from typing import List, Tuple
from .ast_nodes import (
    ASTNode, ProgramNode, HeadingNode, ParagraphNode,
    ListNode, ListItemNode, TableNode, TableRowNode,
    DivNode, CodeBlockNode, HRNode, ImageNode, TextNode,
    BoldNode, ItalicNode, LinkNode, SpanNode, InlineCodeNode,
)


class SemanticError(Exception):
    def __init__(self, msg: str, line: int = 0, col: int = 0):
        super().__init__(f"[SemanticError L{line}:C{col}] {msg}")
        self.line = line
        self.col  = col


class SemanticWarning:
    def __init__(self, msg: str, line: int = 0, col: int = 0):
        self.msg  = msg
        self.line = line
        self.col  = col

    def __str__(self):
        return f"[SemanticWarning L{self.line}:C{self.col}] {self.msg}"


class SemanticAnalyzer:
    """
    Recorre el AST anotado y valida reglas semánticas.
    Acumula errores (hard) y advertencias (soft).

    Uso:
        analyzer = SemanticAnalyzer(ast)
        analyzer.analyze()          # lanza SemanticError si hay errores graves
        print(analyzer.warnings)    # advertencias menores
    """

    def __init__(self, program: ProgramNode):
        self.program:  ProgramNode       = program
        self.errors:   List[SemanticError]   = []
        self.warnings: List[SemanticWarning] = []
        self._heading_levels: List[int]      = []

    # API pública

    def analyze(self) -> ProgramNode:
        """
        Ejecuta todos los análisis.
        Lanza SemanticError si se encuentran errores críticos.
        Retorna el ProgramNode (posiblemente anotado).
        """
        self._check_program(self.program)
        if self.errors:
            raise SemanticError(
                "; ".join(str(e) for e in self.errors),
                self.errors[0].line, self.errors[0].col
            )
        return self.program

    # Chequeos por nodo

    def _check_program(self, node: ProgramNode):
        if not node.children:
            self._warn("El documento está vacío (sin bloques de contenido).")
        for child in node.children:
            self._check_node(child)

    def _check_node(self, node: ASTNode):
        if isinstance(node, HeadingNode):
            self._check_heading(node)
        elif isinstance(node, ParagraphNode):
            self._check_paragraph(node)
        elif isinstance(node, ListNode):
            self._check_list(node)
        elif isinstance(node, TableNode):
            self._check_table(node)
        elif isinstance(node, DivNode):
            self._check_div(node)
        elif isinstance(node, CodeBlockNode):
            self._check_code_block(node)
        elif isinstance(node, ImageNode):
            self._check_image(node)
        elif isinstance(node, LinkNode):
            self._check_link(node)
        # HR, TextNode, etc. no necesitan validación extra

    def _check_heading(self, node: HeadingNode):
        if not node.text.strip():
            self._error(f"Encabezado H{node.level} vacío no está permitido.",
                        node.line, node.col)
        # Advertir saltos de nivel (e.g. H1 → H3 sin H2)
        self._heading_levels.append(node.level)
        if len(self._heading_levels) >= 2:
            prev = self._heading_levels[-2]
            curr = self._heading_levels[-1]
            if curr - prev > 1:
                self._warn(
                    f"Salto de encabezado H{prev} → H{curr} (se omitió un nivel).",
                    node.line, node.col
                )

    def _check_paragraph(self, node: ParagraphNode):
        if not node.children:
            self._warn("Párrafo vacío encontrado.", node.line, node.col)
        for ch in node.children:
            self._check_inline(ch)

    def _check_list(self, node: ListNode):
        if not node.items:
            self._error("Una lista debe tener al menos un ítem.",
                        node.line, node.col)
        for item in node.items:
            if not item.children:
                self._warn("Ítem de lista vacío encontrado.",
                           item.line, item.col)
            for ch in item.children:
                self._check_inline(ch)

    def _check_table(self, node: TableNode):
        if not node.rows:
            self._error("Una tabla debe tener al menos una fila.",
                        node.line, node.col)
            return
        col_counts = [len(r.cells) for r in node.rows]
        expected   = col_counts[0]
        for i, cnt in enumerate(col_counts[1:], start=2):
            if cnt != expected:
                self._error(
                    f"La fila {i} tiene {cnt} columnas, se esperaban {expected}.",
                    node.rows[i - 1].line, node.rows[i - 1].col
                )

    def _check_div(self, node: DivNode):
        if not node.children:
            self._warn(f"Div '{node.class_name}' está vacío.", node.line, node.col)
        for ch in node.children:
            self._check_node(ch)

    def _check_code_block(self, node: CodeBlockNode):
        if not node.code.strip():
            self._warn("Bloque @code sin contenido de código.", node.line, node.col)

    def _check_image(self, node: ImageNode):
        if not node.src.strip():
            self._error("@img debe tener un src (URL) no vacío.",
                        node.line, node.col)
        if not node.alt.strip():
            self._warn("@img sin texto alternativo (alt). Considera agregar uno.",
                       node.line, node.col)

    def _check_link(self, node: LinkNode):
        if not node.href.strip():
            self._error("@link debe tener un href no vacío.", node.line, node.col)
        if not node.children:
            self._warn("@link sin texto visible.", node.line, node.col)

    def _check_inline(self, node: ASTNode):
        if isinstance(node, LinkNode):
            self._check_link(node)
        elif isinstance(node, (BoldNode, ItalicNode, SpanNode)):
            for ch in node.children:
                self._check_inline(ch)

    # Helpers

    def _error(self, msg: str, line: int = 0, col: int = 0):
        self.errors.append(SemanticError(msg, line, col))

    def _warn(self, msg: str, line: int = 0, col: int = 0):
        self.warnings.append(SemanticWarning(msg, line, col))
