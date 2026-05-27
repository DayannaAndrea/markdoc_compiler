"""
ast_nodes.py = Nodos del Árbol de Sintaxis Abstracta (AST)
Fase 2: Define la jerarquía de nodos que el Parser construye.

Cada nodo tiene:
  - line/col  : posición en el fuente (para mensajes de error)
  - Un método repr() para visualización en árbol
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional, Any


# Clase base
class ASTNode:
    """Clase base para todos los nodos del AST."""
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        """Representación visual del árbol (para depuración)."""
        raise NotImplementedError


# Nodo raíz
@dataclass
class ProgramNode(ASTNode):
    """Raíz del AST – representa el documento completo."""
    title:    str             = "Sin título"
    styles:   dict            = field(default_factory=dict)
    children: List[ASTNode]   = field(default_factory=list)
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [f"{pad}Program(title={self.title!r}, styles={self.styles})"]
        for ch in self.children:
            lines.append(ch.tree(indent + 1))
        return "\n".join(lines)

# Nodos de bloque
@dataclass
class HeadingNode(ASTNode):
    level: int                        # 1, 2 ó 3
    text:  str
    line:  int = 0
    col:   int = 0

    def tree(self, indent: int = 0) -> str:
        return "  " * indent + f"Heading(h{self.level}, {self.text!r})"


@dataclass
class ParagraphNode(ASTNode):
    children: List[ASTNode] = field(default_factory=list)
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [f"{pad}Paragraph"]
        for ch in self.children:
            lines.append(ch.tree(indent + 1))
        return "\n".join(lines)


@dataclass
class ListNode(ASTNode):
    ordered:  bool                    # True = <ol>, False = <ul>
    items:    List[ListItemNode] = field(default_factory=list)
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        pad = "  " * indent
        kind = "OrderedList" if self.ordered else "UnorderedList"
        lines = [f"{pad}{kind}"]
        for it in self.items:
            lines.append(it.tree(indent + 1))
        return "\n".join(lines)


@dataclass
class ListItemNode(ASTNode):
    children: List[ASTNode] = field(default_factory=list)
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [f"{pad}ListItem"]
        for ch in self.children:
            lines.append(ch.tree(indent + 1))
        return "\n".join(lines)


@dataclass
class TableNode(ASTNode):
    rows:  List[TableRowNode] = field(default_factory=list)
    line:  int = 0
    col:   int = 0

    def tree(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [f"{pad}Table"]
        for r in self.rows:
            lines.append(r.tree(indent + 1))
        return "\n".join(lines)


@dataclass
class TableRowNode(ASTNode):
    cells: List[str] = field(default_factory=list)
    is_header: bool  = False
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        kind = "HeaderRow" if self.is_header else "Row"
        return "  " * indent + f"TableRow({kind}, {self.cells})"


@dataclass
class DivNode(ASTNode):
    class_name: str             = ""
    children:   List[ASTNode]   = field(default_factory=list)
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [f"{pad}Div(class={self.class_name!r})"]
        for ch in self.children:
            lines.append(ch.tree(indent + 1))
        return "\n".join(lines)


@dataclass
class CodeBlockNode(ASTNode):
    language: str = ""
    code:     str = ""
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        snippet = self.code[:40].replace("\n", "↵")
        return "  " * indent + f"CodeBlock(lang={self.language!r}, code={snippet!r})"


@dataclass
class HRNode(ASTNode):
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        return "  " * indent + "HR"


@dataclass
class ImageNode(ASTNode):
    src: str = ""
    alt: str = ""
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        return "  " * indent + f"Image(src={self.src!r}, alt={self.alt!r})"


# Nodos en línea (inline)
@dataclass
class TextNode(ASTNode):
    """Texto plano."""
    text: str = ""
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        return "  " * indent + f"Text({self.text!r})"


@dataclass
class BoldNode(ASTNode):
    children: List[ASTNode] = field(default_factory=list)
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [f"{pad}Bold"]
        for ch in self.children:
            lines.append(ch.tree(indent + 1))
        return "\n".join(lines)


@dataclass
class ItalicNode(ASTNode):
    children: List[ASTNode] = field(default_factory=list)
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [f"{pad}Italic"]
        for ch in self.children:
            lines.append(ch.tree(indent + 1))
        return "\n".join(lines)


@dataclass
class LinkNode(ASTNode):
    href:     str           = ""
    children: List[ASTNode] = field(default_factory=list)
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [f"{pad}Link(href={self.href!r})"]
        for ch in self.children:
            lines.append(ch.tree(indent + 1))
        return "\n".join(lines)


@dataclass
class SpanNode(ASTNode):
    class_name: str         = ""
    children:   List[ASTNode] = field(default_factory=list)
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        pad = "  " * indent
        lines = [f"{pad}Span(class={self.class_name!r})"]
        for ch in self.children:
            lines.append(ch.tree(indent + 1))
        return "\n".join(lines)


@dataclass
class InlineCodeNode(ASTNode):
    code: str = ""
    line: int = 0
    col:  int = 0

    def tree(self, indent: int = 0) -> str:
        return "  " * indent + f"InlineCode({self.code!r})"
