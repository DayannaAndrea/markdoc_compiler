"""
parser.py = Analizador Sintáctico (Parser) del compilador MarkDoc
Fase 2: Recibe la lista de tokens y construye el AST.

Técnica: Descenso recursivo (Recursive Descent Parser)

Gramática (BNF simplificada):
  program      → page_decl? style_decl? block* EOF
  page_decl    → AT_PAGE STRING
  style_decl   → AT_STYLE attr_list
  block        → heading | paragraph | list | olist | table
                | div | code_block | hr | image
  heading      → (H1|H2|H3) TEXT
  paragraph    → AT_PARA LBRACE content RBRACE
  list         → AT_LIST LBRACE list_item+ RBRACE
  olist        → AT_OLIST LBRACE list_item+ RBRACE
  list_item    → DASH content NEWLINE?
  table        → AT_TABLE LBRACE table_row+ RBRACE
  table_row    → PIPE (TEXT PIPE)+ 
  div          → AT_DIV (LBRACKET IDENT RBRACKET)? LBRACE block* RBRACE
  code_block   → AT_CODE (LBRACKET IDENT RBRACKET)? LBRACE TEXT* RBRACE
  hr           → AT_HR
  image        → AT_IMG LBRACKET STRING RBRACKET STRING
  content      → (TEXT | inline_elem)*
  inline_elem  → bold | italic | link | inline_code | span
  bold         → AT_BOLD LBRACE content RBRACE
  italic       → AT_ITALIC LBRACE content RBRACE
  link         → AT_LINK LBRACKET STRING RBRACKET LBRACE content RBRACE
  span         → AT_SPAN (LBRACKET IDENT RBRACKET)? LBRACE content RBRACE
  inline_code  → AT_CODE LBRACE TEXT* RBRACE   (sin corchete de lenguaje)
  attr_list    → (IDENT EQUALS STRING)*
"""

from __future__ import annotations
from typing import List, Optional
from .tokens import Token, TT
from .ast_nodes import (
    ASTNode, ProgramNode, HeadingNode, ParagraphNode,
    ListNode, ListItemNode, TableNode, TableRowNode,
    DivNode, CodeBlockNode, HRNode, ImageNode, TextNode,
    BoldNode, ItalicNode, LinkNode, SpanNode, InlineCodeNode,
)

class ParseError(Exception):
    def __init__(self, msg: str, line: int, col: int):
        super().__init__(f"[ParseError L{line}:C{col}] {msg}")
        self.line = line
        self.col  = col

class Parser:
    """
    Construye el AST a partir de la lista de tokens del Lexer.

    Uso:
        parser = Parser(tokens)
        ast    = parser.parse()
    """

    # Tokens de directiva de bloque
    BLOCK_STARTS = {
        TT.AT_PARA, TT.AT_LIST, TT.AT_OLIST, TT.AT_TABLE,
        TT.AT_DIV,  TT.AT_CODE, TT.AT_HR,    TT.AT_IMG,
        TT.H1, TT.H2, TT.H3,
    }

    # Tokens de directiva inline
    INLINE_STARTS = {
        TT.AT_BOLD, TT.AT_ITALIC, TT.AT_LINK,
        TT.AT_SPAN, TT.AT_CODE,
    }

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos    = 0

    # Helpers de posición

    def _cur(self) -> Token:
        return self.tokens[self.pos]

    def _peek(self, offset: int = 1) -> Token:
        p = self.pos + offset
        return self.tokens[p] if p < len(self.tokens) else self.tokens[-1]

    def _advance(self) -> Token:
        tok = self.tokens[self.pos]
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return tok

    def _expect(self, tt: TT) -> Token:
        tok = self._cur()
        if tok.type != tt:
            raise ParseError(
                f"Se esperaba '{tt.value}', encontrado '{tok.type.name}' ({tok.value!r})",
                tok.line, tok.col
            )
        return self._advance()

    def _match(self, *types: TT) -> bool:
        return self._cur().type in types

    def _skip_comments(self):
        while self._cur().type == TT.COMMENT:
            self._advance()

    # Regla raíz

    def parse(self) -> ProgramNode:
        self._skip_comments()
        node = ProgramNode(line=self._cur().line, col=self._cur().col)

        # Declaración @page (opcional)
        if self._match(TT.AT_PAGE):
            self._advance()
            node.title = self._expect(TT.STRING).value

        self._skip_comments()

        # Declaración @style (opcional)
        if self._match(TT.AT_STYLE):
            self._advance()
            node.styles = self._parse_attr_list()

        self._skip_comments()

        # Cuerpo del documento: secuencia de bloques
        while not self._match(TT.EOF):
            self._skip_comments()
            if self._match(TT.EOF):
                break
            blk = self._parse_block()
            if blk:
                node.children.append(blk)

        return node

    # Lista de atributos  key="value"

    def _parse_attr_list(self) -> dict:
        attrs = {}
        while self._match(TT.IDENT):
            key = self._advance().value
            self._expect(TT.EQUALS)
            val = self._expect(TT.STRING).value
            attrs[key] = val
        return attrs

    # Bloque

    def _parse_block(self) -> Optional[ASTNode]:
        tok = self._cur()

        if tok.type in (TT.H1, TT.H2, TT.H3):
            return self._parse_heading()
        if tok.type == TT.AT_PARA:
            return self._parse_paragraph()
        if tok.type == TT.AT_LIST:
            return self._parse_list(ordered=False)
        if tok.type == TT.AT_OLIST:
            return self._parse_list(ordered=True)
        if tok.type == TT.AT_TABLE:
            return self._parse_table()
        if tok.type == TT.AT_DIV:
            return self._parse_div()
        if tok.type == TT.AT_CODE:
            return self._parse_code_block()
        if tok.type == TT.AT_HR:
            self._advance()
            return HRNode(line=tok.line, col=tok.col)
        if tok.type == TT.AT_IMG:
            return self._parse_image()

        # Token no esperado: saltar con advertencia (tolerancia de errores)
        self._advance()
        return None

    # Encabezado

    def _parse_heading(self) -> HeadingNode:
        tok   = self._advance()
        level = {TT.H1: 1, TT.H2: 2, TT.H3: 3}[tok.type]
        return HeadingNode(level=level, text=tok.value, line=tok.line, col=tok.col)

    # Párrafo

    def _parse_paragraph(self) -> ParagraphNode:
        tok = self._advance()           # consume @para
        self._expect(TT.LBRACE)
        children = self._parse_content()
        self._expect(TT.RBRACE)
        return ParagraphNode(children=children, line=tok.line, col=tok.col)

    # Lista

    def _parse_list(self, ordered: bool) -> ListNode:
        tok = self._advance()           # consume @list / @olist
        self._expect(TT.LBRACE)
        items = []
        while not self._match(TT.RBRACE, TT.EOF):
            self._skip_comments()
            if self._match(TT.RBRACE, TT.EOF):
                break
            if self._match(TT.DASH):
                items.append(self._parse_list_item())
            else:
                self._advance()         # saltar token inesperado
        self._expect(TT.RBRACE)
        return ListNode(ordered=ordered, items=items, line=tok.line, col=tok.col)

    def _parse_list_item(self) -> ListItemNode:
        tok = self._advance()           # consume -
        children = self._parse_content(stop_at={TT.DASH, TT.RBRACE})
        return ListItemNode(children=children, line=tok.line, col=tok.col)

    # Tabla

    def _parse_table(self) -> TableNode:
        tok = self._advance()           # consume @table
        self._expect(TT.LBRACE)
        rows      = []
        is_first  = True
        while not self._match(TT.RBRACE, TT.EOF):
            self._skip_comments()
            if self._match(TT.RBRACE, TT.EOF):
                break
            if self._match(TT.PIPE):
                row = self._parse_table_row(is_header=is_first)
                rows.append(row)
                is_first = False
            else:
                self._advance()
        self._expect(TT.RBRACE)
        return TableNode(rows=rows, line=tok.line, col=tok.col)

    def _parse_table_row(self, is_header: bool) -> TableRowNode:
        tok   = self._advance()         # consume el primer |
        cells = []
        while self._match(TT.TEXT):
            cells.append(self._advance().value)
            if self._match(TT.PIPE):
                self._advance()         # consume | separador
        return TableRowNode(cells=cells, is_header=is_header, line=tok.line, col=tok.col)

    # Div

    def _parse_div(self) -> DivNode:
        tok   = self._advance()         # consume @div
        cls   = ""
        if self._match(TT.LBRACKET):
            self._advance()
            cls = self._expect(TT.IDENT).value
            self._expect(TT.RBRACKET)
        self._expect(TT.LBRACE)
        children: List[ASTNode] = []
        while not self._match(TT.RBRACE, TT.EOF):
            self._skip_comments()
            if self._match(TT.RBRACE, TT.EOF):
                break
            blk = self._parse_block()
            if blk:
                children.append(blk)
        self._expect(TT.RBRACE)
        return DivNode(class_name=cls, children=children, line=tok.line, col=tok.col)

    # Bloque de código

    def _parse_code_block(self) -> CodeBlockNode:
        tok  = self._advance()          # consume @code
        lang = ""
        if self._match(TT.LBRACKET):
            self._advance()
            lang = self._cur().value if self._match(TT.IDENT) else ""
            if self._match(TT.IDENT):
                self._advance()
            self._expect(TT.RBRACKET)
        self._expect(TT.LBRACE)
        parts = []
        while not self._match(TT.RBRACE, TT.EOF):
            parts.append(self._advance().value)
        self._expect(TT.RBRACE)
        code = " ".join(p for p in parts if p.strip())
        return CodeBlockNode(language=lang, code=code, line=tok.line, col=tok.col)

    # Imagen

    def _parse_image(self) -> ImageNode:
        tok = self._advance()           # consume @img
        src, alt = "", ""
        if self._match(TT.LBRACKET):
            self._advance()
            src = self._expect(TT.STRING).value
            self._expect(TT.RBRACKET)
        if self._match(TT.STRING):
            alt = self._advance().value
        return ImageNode(src=src, alt=alt, line=tok.line, col=tok.col)

    # Contenido (mixtura de texto e inline)

    def _parse_content(self, stop_at: set = None) -> List[ASTNode]:
        """
        Parsea una secuencia de nodos inline:
        texto plano y directivas @bold/@italic/@link/@span/@code
        hasta encontrar } o EOF (o tokens en stop_at).
        """
        stop = {TT.RBRACE, TT.EOF}
        if stop_at:
            stop = stop | stop_at

        children: List[ASTNode] = []

        while not self._cur().type in stop:
            tok = self._cur()

            if tok.type == TT.TEXT:
                children.append(TextNode(text=self._advance().value,
                                         line=tok.line, col=tok.col))
            elif tok.type == TT.AT_BOLD:
                children.append(self._parse_inline_wrap(BoldNode))
            elif tok.type == TT.AT_ITALIC:
                children.append(self._parse_inline_wrap(ItalicNode))
            elif tok.type == TT.AT_SPAN:
                children.append(self._parse_span())
            elif tok.type == TT.AT_LINK:
                children.append(self._parse_link())
            elif tok.type == TT.AT_CODE:
                children.append(self._parse_inline_code())
            elif tok.type == TT.COMMENT:
                self._advance()
            else:
                # Texto suelto de tokens como IDENT/NUMBER dentro de contenido
                if tok.type in (TT.IDENT, TT.NUMBER, TT.STRING):
                    children.append(TextNode(text=self._advance().value,
                                             line=tok.line, col=tok.col))
                else:
                    break  # token inesperado → salir del contenido

        return children

    def _parse_inline_wrap(self, NodeClass) -> ASTNode:
        """Parsea  @bold{...}  o  @italic{...}"""
        tok = self._advance()           # consume @bold / @italic
        self._expect(TT.LBRACE)
        children = self._parse_content()
        self._expect(TT.RBRACE)
        node = NodeClass(children=children, line=tok.line, col=tok.col)
        return node

    def _parse_span(self) -> SpanNode:
        tok = self._advance()           # consume @span
        cls = ""
        if self._match(TT.LBRACKET):
            self._advance()
            cls = self._cur().value if self._match(TT.IDENT, TT.TEXT) else ""
            if self._match(TT.IDENT, TT.TEXT):
                self._advance()
            self._expect(TT.RBRACKET)
        self._expect(TT.LBRACE)
        children = self._parse_content()
        self._expect(TT.RBRACE)
        return SpanNode(class_name=cls, children=children, line=tok.line, col=tok.col)

    def _parse_link(self) -> LinkNode:
        tok = self._advance()           # consume @link
        href = ""
        if self._match(TT.LBRACKET):
            self._advance()
            href = self._expect(TT.STRING).value
            self._expect(TT.RBRACKET)
        self._expect(TT.LBRACE)
        children = self._parse_content()
        self._expect(TT.RBRACE)
        return LinkNode(href=href, children=children, line=tok.line, col=tok.col)

    def _parse_inline_code(self) -> InlineCodeNode:
        tok = self._advance()           # consume @code
        # @code inline: NO tiene [lang]
        if self._match(TT.LBRACKET):
            # tiene lenguaje → es bloque, no inline; tolerar igual
            self._advance()
            if self._match(TT.IDENT):
                self._advance()
            self._expect(TT.RBRACKET)
        self._expect(TT.LBRACE)
        parts = []
        while not self._match(TT.RBRACE, TT.EOF):
            parts.append(self._advance().value)
        self._expect(TT.RBRACE)
        return InlineCodeNode(code=" ".join(parts), line=tok.line, col=tok.col)
