"""
lexer.py = Analizador Léxico (Lexer / Scanner) del compilador MarkDoc
Fase 1: Convierte código fuente en una secuencia de tokens.

Estrategia:
- Modo NORMAL : reconoce directivas, encabezados, símbolos
- Modo CONTENT : dentro de { } recopila texto libre e inline-directives
"""

from __future__ import annotations
from typing import List
from .tokens import Token, TT, DIRECTIVE_MAP

class LexerError(Exception):
    def __init__(self, msg: str, line: int, col: int):
        super().__init__(f"[LexerError L{line}:C{col}] {msg}")
        self.line = line
        self.col  = col

class Lexer:
    """
    Analizador léxico para MarkDoc.

    Uso:
        lexer  = Lexer(source_code)
        tokens = lexer.tokenize()
    """

    SPECIAL = set('@{}[]"|=\n')      # Caracteres que terminan un TEXT libre
    PIPE_NL  = set('|\n')

    def __init__(self, source: str):
        self.src    = source
        self.pos    = 0
        self.line   = 1
        self.col    = 1
        self.tokens: List[Token] = []
        self._brace_depth = 0          # rastrear profundidad de llaves

    # Helpers de posición

    def _cur(self) -> str:
        return self.src[self.pos] if self.pos < len(self.src) else ""

    def _peek(self, offset: int = 1) -> str:
        p = self.pos + offset
        return self.src[p] if p < len(self.src) else ""

    def _advance(self) -> str:
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return ch

    def _add(self, tt: TT, val: str, line: int, col: int):
        self.tokens.append(Token(tt, val, line, col))

    def _skip_spaces(self):
        """Salta espacios y tabulaciones (NO saltos de línea)."""
        while self._cur() in (" ", "\t", "\r"):
            self._advance()

    def _skip_to_eol(self):
        """Avanza hasta el final de la línea (sin consumir \\n)."""
        while self._cur() and self._cur() != "\n":
            self._advance()

    # Lectores de fragmentos

    def _read_string(self, line: int, col: int) -> str:
        """Lee una cadena entre comillas dobles. Ya se consumió la primera "."""
        result = []
        while self.pos < len(self.src):
            ch = self._cur()
            if ch == '"':
                self._advance()
                return "".join(result)
            if ch == "\n":
                raise LexerError("Cadena sin cerrar (falta \")", line, col)
            if ch == "\\":
                self._advance()
                esc = self._advance()
                result.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(esc, esc))
            else:
                result.append(self._advance())
        raise LexerError("Cadena sin cerrar al final del archivo", line, col)

    def _read_directive(self) -> str:
        """Lee el nombre de la directiva (el @ ya fue consumido)."""
        name = "@"
        while self._cur().isalpha() or self._cur() == "_":
            name += self._advance()
        return name

    def _read_heading_text(self) -> str:
        """Lee texto del encabezado hasta el fin de línea."""
        self._skip_spaces()
        buf = []
        while self._cur() and self._cur() != "\n":
            buf.append(self._advance())
        return "".join(buf).strip()

    def _read_content_text(self) -> str:
        """
        Dentro de bloques { }, lee texto libre hasta encontrar
        un carácter especial (@, {, }, \", [, |, \n).
        """
        buf = []
        stop = self.SPECIAL | {"]"}
        while self._cur() and self._cur() not in stop:
            buf.append(self._advance())
        return "".join(buf)

    def _read_cell_text(self) -> str:
        """Texto dentro de una celda de tabla: hasta | o \n."""
        buf = []
        while self._cur() and self._cur() not in self.PIPE_NL:
            buf.append(self._advance())
        return "".join(buf).strip()

    def _read_ident(self) -> str:
        buf = []
        while self._cur().isalnum() or self._cur() in "-_":
            buf.append(self._advance())
        return "".join(buf)

    # Tokenización principal

    def tokenize(self) -> List[Token]:
        """
        Recorre el código fuente y produce la lista de tokens.
        Retorna la lista con EOF al final.
        """
        while self.pos < len(self.src):
            self._skip_spaces()
            if self.pos >= len(self.src):
                break

            ch   = self._cur()
            ln   = self.line
            cl   = self.col

            # Salto de línea
            if ch == "\n":
                self._advance()
                continue

            # Comentario de línea
            if ch == "/" and self._peek() == "/":
                comment_text = []
                self._advance(); self._advance()        # consume //
                while self._cur() and self._cur() != "\n":
                    comment_text.append(self._advance())
                self._add(TT.COMMENT, "".join(comment_text).strip(), ln, cl)
                continue

            # Encabezados  # / ## / ### (solo en nivel raíz)
            if ch == "#" and self._brace_depth == 0:
                count = 0
                while self._cur() == "#":
                    count += 1
                    self._advance()
                count = min(count, 3)
                htype = {1: TT.H1, 2: TT.H2, 3: TT.H3}[count]
                text  = self._read_heading_text()
                self._add(htype, text, ln, cl)
                continue

            # Directivas  @keyword
            if ch == "@":
                next_ch = self.src[self.pos + 1] if self.pos + 1 < len(self.src) else ""
                if not next_ch.isalpha():
                    # @ literal (p.ej. dentro de @code{@})
                    self._advance()
                    self._add(TT.TEXT, "@", ln, cl)
                    continue
                self._advance()              # consume @
                name = self._read_directive()
                tt   = DIRECTIVE_MAP.get(name)
                if tt is None:
                    raise LexerError(f"Directiva desconocida: '{name}'", ln, cl)
                self._add(tt, name, ln, cl)
                continue

            # Cadena  "..."
            if ch == '"':
                self._advance()          # consume "
                s = self._read_string(ln, cl)
                self._add(TT.STRING, s, ln, cl)
                continue

            # Llaves
            if ch == "{":
                self._advance()
                self._brace_depth += 1
                self._add(TT.LBRACE, "{", ln, cl)
                continue

            if ch == "}":
                self._advance()
                self._brace_depth = max(0, self._brace_depth - 1)
                self._add(TT.RBRACE, "}", ln, cl)
                continue

            # Corchetes
            if ch == "[":
                self._advance()
                self._add(TT.LBRACKET, "[", ln, cl)
                continue

            if ch == "]":
                self._advance()
                self._add(TT.RBRACKET, "]", ln, cl)
                continue

            # Pipe (tabla)
            if ch == "|":
                self._advance()
                self._add(TT.PIPE, "|", ln, cl)
                # Leer celdas de tabla en la misma línea
                while self._cur() and self._cur() != "\n":
                    self._skip_spaces()
                    if self._cur() == "|":
                        self._advance()
                        self._add(TT.PIPE, "|", self.line, self.col)
                        continue
                    if self._cur() in ("\n", ""):
                        break
                    text = self._read_cell_text()
                    if text:
                        self._add(TT.TEXT, text, self.line, self.col)
                continue

            # Guión de ítem de lista -
            if ch == "-":
                self._advance()
                self._add(TT.DASH, "-", ln, cl)
                continue

            # Igual
            if ch == "=":
                self._advance()
                self._add(TT.EQUALS, "=", ln, cl)
                continue

            # Texto dentro de bloques { } 
            if self._brace_depth > 0:
                text = self._read_content_text()
                if text.strip():
                    self._add(TT.TEXT, text, ln, cl)
                elif not text:
                    self._advance()          # evitar bucle infinito
                continue

            # Identificador / número (atributos fuera de bloques)
            if ch.isalpha() or ch == "_":
                ident = self._read_ident()
                self._add(TT.IDENT, ident, ln, cl)
                continue

            if ch.isdigit():
                num = []
                while self._cur().isdigit() or self._cur() == ".":
                    num.append(self._advance())
                self._add(TT.NUMBER, "".join(num), ln, cl)
                continue

            # Carácter desconocido: saltar con advertencia
            self._advance()     # consumir y continuar

        self._add(TT.EOF, "", self.line, self.col)
        return self.tokens
