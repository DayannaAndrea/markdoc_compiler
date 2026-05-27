"""
ir.py  –  Generador de Representación Intermedia (IR)
Fase 4: Transforma el AST anotado en una estructura de datos
        independiente del formato de salida.

La IR es un diccionario JSON-serializable que sirve como
formato puente antes de la generación de código final.

Estructura de la IR:
{
  "type": "DOCUMENT",
  "meta": { "title": "...", "theme": "...", ... },
  "body": [
    { "type": "HEADING", "level": 1, "text": "..." },
    { "type": "PARAGRAPH", "children": [...] },
    { "type": "LIST", "ordered": false, "items": [[...]] },
    { "type": "TABLE", "header": [...], "rows": [[...]] },
    { "type": "DIV", "class": "...", "children": [...] },
    { "type": "CODE_BLOCK", "language": "...", "code": "..." },
    { "type": "HR" },
    { "type": "IMAGE", "src": "...", "alt": "..." },
    // Nodos inline:
    { "type": "TEXT", "value": "..." },
    { "type": "BOLD", "children": [...] },
    { "type": "ITALIC", "children": [...] },
    { "type": "LINK", "href": "...", "children": [...] },
    { "type": "SPAN", "class": "...", "children": [...] },
    { "type": "INLINE_CODE", "code": "..." },
  ]
}
"""

from __future__ import annotations
import json
from typing import Any, Dict, List
from .ast_nodes import (
    ASTNode, ProgramNode, HeadingNode, ParagraphNode,
    ListNode, ListItemNode, TableNode, TableRowNode,
    DivNode, CodeBlockNode, HRNode, ImageNode, TextNode,
    BoldNode, ItalicNode, LinkNode, SpanNode, InlineCodeNode,
)

class IRGenerator:
    """
    Transforma el AST en un diccionario (IR).

    Uso:
        irgen = IRGenerator(ast)
        ir    = irgen.generate()        # → dict
        json_str = irgen.to_json()      # → str JSON indentado
    """

    def __init__(self, program: ProgramNode):
        self.program = program

    # API pública

    def generate(self) -> Dict[str, Any]:
        return self._visit_program(self.program)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.generate(), ensure_ascii=False, indent=indent)

    # Visitantes por tipo de nodo

    def _visit_program(self, node: ProgramNode) -> dict:
        meta = {"title": node.title}
        meta.update(node.styles)           # theme, font, etc.
        return {
            "type": "DOCUMENT",
            "meta": meta,
            "body": [self._visit(ch) for ch in node.children],
        }

    def _visit(self, node: ASTNode) -> dict:
        dispatch = {
            HeadingNode:    self._visit_heading,
            ParagraphNode:  self._visit_paragraph,
            ListNode:       self._visit_list,
            TableNode:      self._visit_table,
            DivNode:        self._visit_div,
            CodeBlockNode:  self._visit_code_block,
            HRNode:         self._visit_hr,
            ImageNode:      self._visit_image,
            TextNode:       self._visit_text,
            BoldNode:       self._visit_bold,
            ItalicNode:     self._visit_italic,
            LinkNode:       self._visit_link,
            SpanNode:       self._visit_span,
            InlineCodeNode: self._visit_inline_code,
        }
        handler = dispatch.get(type(node))
        if handler:
            return handler(node)
        return {"type": "UNKNOWN", "raw": repr(node)}

    def _visit_heading(self, node: HeadingNode) -> dict:
        return {"type": "HEADING", "level": node.level, "text": node.text}

    def _visit_paragraph(self, node: ParagraphNode) -> dict:
        return {
            "type":     "PARAGRAPH",
            "children": [self._visit(ch) for ch in node.children],
        }

    def _visit_list(self, node: ListNode) -> dict:
        return {
            "type":    "LIST",
            "ordered": node.ordered,
            "items":   [[self._visit(c) for c in item.children]
                        for item in node.items],
        }

    def _visit_table(self, node: TableNode) -> dict:
        header = []
        rows   = []
        for row in node.rows:
            if row.is_header:
                header = row.cells
            else:
                rows.append(row.cells)
        return {"type": "TABLE", "header": header, "rows": rows}

    def _visit_div(self, node: DivNode) -> dict:
        return {
            "type":     "DIV",
            "class":    node.class_name,
            "children": [self._visit(ch) for ch in node.children],
        }

    def _visit_code_block(self, node: CodeBlockNode) -> dict:
        return {"type": "CODE_BLOCK", "language": node.language, "code": node.code}

    def _visit_hr(self, node: HRNode) -> dict:
        return {"type": "HR"}

    def _visit_image(self, node: ImageNode) -> dict:
        return {"type": "IMAGE", "src": node.src, "alt": node.alt}

    def _visit_text(self, node: TextNode) -> dict:
        return {"type": "TEXT", "value": node.text}

    def _visit_bold(self, node: BoldNode) -> dict:
        return {"type": "BOLD", "children": [self._visit(ch) for ch in node.children]}

    def _visit_italic(self, node: ItalicNode) -> dict:
        return {"type": "ITALIC", "children": [self._visit(ch) for ch in node.children]}

    def _visit_link(self, node: LinkNode) -> dict:
        return {
            "type":     "LINK",
            "href":     node.href,
            "children": [self._visit(ch) for ch in node.children],
        }

    def _visit_span(self, node: SpanNode) -> dict:
        return {
            "type":     "SPAN",
            "class":    node.class_name,
            "children": [self._visit(ch) for ch in node.children],
        }

    def _visit_inline_code(self, node: InlineCodeNode) -> dict:
        return {"type": "INLINE_CODE", "code": node.code}
