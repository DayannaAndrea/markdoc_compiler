"""
codegen.py  –  Generador de Código HTML
Fase 5: Transforma la IR (dict) en código HTML completo y válido.

El generador soporta:
  - Temas: light / dark / sepia
  - Familias tipográficas: sans-serif / serif / mono
  - Highlighting básico de bloques @code (coloreado por lenguaje)
  - Tabla de contenidos automática (TOC)
  - HTML semántico (header, main, footer, nav)
"""

from __future__ import annotations
from typing import Any, Dict, List
import html as html_module


# Estilos CSS por tema
THEMES: Dict[str, Dict[str, str]] = {
    "light": {
        "--bg":        "#ffffff",
        "--bg-alt":    "#f5f5f5",
        "--text":      "#1a1a1a",
        "--text-muted":"#666666",
        "--accent":    "#2563eb",
        "--border":    "#e0e0e0",
        "--code-bg":   "#f0f0f0",
        "--code-text": "#c7254e",
        "--link":      "#2563eb",
    },
    "dark": {
        "--bg":        "#0f0f0f",
        "--bg-alt":    "#1a1a1a",
        "--text":      "#e8e8e8",
        "--text-muted":"#888888",
        "--accent":    "#60a5fa",
        "--border":    "#333333",
        "--code-bg":   "#1e1e1e",
        "--code-text": "#f97316",
        "--link":      "#60a5fa",
    },
    "sepia": {
        "--bg":        "#f4efe6",
        "--bg-alt":    "#ede8df",
        "--text":      "#3e2c1a",
        "--text-muted":"#7a6048",
        "--accent":    "#a0522d",
        "--border":    "#d6cfc4",
        "--code-bg":   "#e8e0d0",
        "--code-text": "#8b1a1a",
        "--link":      "#a0522d",
    },
}

FONT_STACKS = {
    "sans-serif": "'Segoe UI', system-ui, -apple-system, sans-serif",
    "serif":      "'Georgia', 'Times New Roman', serif",
    "mono":       "'JetBrains Mono', 'Fira Code', 'Consolas', monospace",
}

BASE_CSS = """
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

body {
  background-color: var(--bg);
  color: var(--text);
  font-family: var(--font-family);
  font-size: 17px;
  line-height: 1.75;
  padding: 0;
}

.page-wrapper {
  max-width: 860px;
  margin: 0 auto;
  padding: 2rem 1.5rem 4rem;
}

/* ── Encabezados ── */
h1, h2, h3 {
  color: var(--text);
  font-weight: 700;
  line-height: 1.25;
  margin-top: 2rem;
  margin-bottom: 0.6rem;
}
h1 { font-size: 2.2rem; border-bottom: 3px solid var(--accent); padding-bottom: 0.3rem; }
h2 { font-size: 1.6rem; border-bottom: 1px solid var(--border); padding-bottom: 0.2rem; }
h3 { font-size: 1.2rem; }

/* ── Párrafo ── */
p { margin-bottom: 1rem; }

/* ── Listas ── */
ul, ol { margin: 0.5rem 0 1rem 1.6rem; }
li { margin-bottom: 0.3rem; }

/* ── Tabla ── */
table {
  width: 100%;
  border-collapse: collapse;
  margin: 1.2rem 0;
  font-size: 0.95rem;
}
th {
  background: var(--accent);
  color: #fff;
  padding: 0.55rem 0.9rem;
  text-align: left;
  font-weight: 600;
}
td {
  padding: 0.5rem 0.9rem;
  border-bottom: 1px solid var(--border);
}
tr:nth-child(even) td { background: var(--bg-alt); }

/* ── Código ── */
code {
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
  font-size: 0.88em;
  background: var(--code-bg);
  color: var(--code-text);
  padding: 0.15em 0.4em;
  border-radius: 4px;
}
pre {
  background: var(--code-bg);
  border: 1px solid var(--border);
  border-left: 4px solid var(--accent);
  border-radius: 6px;
  padding: 1.1rem 1.2rem;
  overflow-x: auto;
  margin: 1rem 0;
}
pre code {
  background: transparent;
  color: var(--text);
  padding: 0;
  font-size: 0.9rem;
  line-height: 1.6;
}
.lang-badge {
  font-size: 0.72rem;
  color: var(--text-muted);
  float: right;
  margin-bottom: 0.3rem;
  font-family: monospace;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

/* ── HR ── */
hr {
  border: none;
  border-top: 2px solid var(--border);
  margin: 2rem 0;
}

/* ── Imagen ── */
img { max-width: 100%; height: auto; border-radius: 6px; margin: 0.8rem 0; }
figure { margin: 1rem 0; }
figcaption { font-size: 0.85rem; color: var(--text-muted); text-align: center; }

/* ── Enlace ── */
a { color: var(--link); text-decoration: none; border-bottom: 1px solid transparent; }
a:hover { border-bottom-color: var(--link); }

/* ── Bold / Italic ── */
strong { font-weight: 700; }
em { font-style: italic; }

/* ── DIV con clase ── */
.container { max-width: 680px; margin: 0 auto; }
.highlight { background: var(--bg-alt); border-left: 4px solid var(--accent);
             padding: 0.8rem 1rem; border-radius: 0 6px 6px 0; margin: 1rem 0; }
.note      { background: #fffbeb; border-left: 4px solid #f59e0b;
             padding: 0.8rem 1rem; border-radius: 0 6px 6px 0; margin: 1rem 0; }
.warning   { background: #fff1f2; border-left: 4px solid #f43f5e;
             padding: 0.8rem 1rem; border-radius: 0 6px 6px 0; margin: 1rem 0; }

/* ── TOC ── */
nav.toc {
  background: var(--bg-alt);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 1rem 1.2rem;
  margin-bottom: 2rem;
  font-size: 0.9rem;
}
nav.toc h4 { font-size: 0.9rem; color: var(--text-muted); margin-bottom: 0.5rem; }
nav.toc ul { margin: 0; list-style: none; padding: 0; }
nav.toc li { margin: 0.2rem 0; }
nav.toc li.level2 { padding-left: 1rem; }
nav.toc li.level3 { padding-left: 2rem; }
nav.toc a  { color: var(--text-muted); font-size: 0.88rem; }
nav.toc a:hover { color: var(--link); }

/* ── Header del documento ── */
header.doc-header {
  border-bottom: 1px solid var(--border);
  padding-bottom: 1.2rem;
  margin-bottom: 2rem;
}
header.doc-header h1 {
  font-size: 2.6rem;
  border: none;
  margin: 0;
}

footer.doc-footer {
  margin-top: 4rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border);
  font-size: 0.8rem;
  color: var(--text-muted);
}
"""

class CodeGenerator:
    """
    Genera HTML completo a partir de la IR.

    Uso:
        cg   = CodeGenerator(ir_dict)
        html = cg.generate()
    """

    def __init__(self, ir: Dict[str, Any]):
        self.ir    = ir
        self.meta  = ir.get("meta", {})
        self.body  = ir.get("body", [])
        self._slug_counter: Dict[str, int] = {}

    # API pública

    def generate(self) -> str:
        theme = self.meta.get("theme", "light")
        font  = self.meta.get("font",  "sans-serif")
        title = html_module.escape(self.meta.get("title", "Documento MarkDoc"))

        css_vars   = self._build_css_vars(theme, font)
        toc_html   = self._build_toc()
        body_html  = self._render_blocks(self.body)
        timestamp  = "Generado por el Compilador MarkDoc"

        return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>
{css_vars}
{BASE_CSS}
  </style>
</head>
<body>
  <div class="page-wrapper">
    <header class="doc-header">
      <h1>{title}</h1>
    </header>
    <main>
{toc_html}
{body_html}
    </main>
    <footer class="doc-footer">
      <p>{timestamp}</p>
    </footer>
  </div>
</body>
</html>"""

    # CSS variables

    def _build_css_vars(self, theme: str, font: str) -> str:
        theme_vars = THEMES.get(theme, THEMES["light"])
        font_stack = FONT_STACKS.get(font, FONT_STACKS["sans-serif"])
        lines = ["  :root {"]
        for k, v in theme_vars.items():
            lines.append(f"    {k}: {v};")
        lines.append(f"    --font-family: {font_stack};")
        lines.append("  }")
        return "\n".join(lines)

    # Tabla de contenidos

    def _build_toc(self) -> str:
        headings = [b for b in self.body if b.get("type") == "HEADING"]
        if len(headings) < 2:
            return ""
        items = []
        for h in headings:
            level = h["level"]
            text  = html_module.escape(h["text"])
            slug  = self._slugify(h["text"])
            items.append(f'      <li class="level{level}"><a href="#{slug}">{text}</a></li>')
        return (
            '    <nav class="toc">\n'
            '      <h4>Tabla de Contenidos</h4>\n'
            '      <ul>\n'
            + "\n".join(items) +
            '\n      </ul>\n'
            '    </nav>'
        )

    # Renderizado de bloques

    def _render_blocks(self, blocks: List[dict]) -> str:
        return "\n".join(self._render_block(b) for b in blocks)

    def _render_block(self, b: dict) -> str:
        t = b.get("type")
        if t == "HEADING":    return self._render_heading(b)
        if t == "PARAGRAPH":  return self._render_paragraph(b)
        if t == "LIST":       return self._render_list(b)
        if t == "TABLE":      return self._render_table(b)
        if t == "DIV":        return self._render_div(b)
        if t == "CODE_BLOCK": return self._render_code_block(b)
        if t == "HR":         return "      <hr>"
        if t == "IMAGE":      return self._render_image(b)
        return ""

    def _render_heading(self, b: dict) -> str:
        lvl  = b["level"]
        text = html_module.escape(b["text"])
        slug = self._slugify(b["text"])
        return f'      <h{lvl} id="{slug}">{text}</h{lvl}>'

    def _render_paragraph(self, b: dict) -> str:
        inner = self._render_inlines(b.get("children", []))
        return f"      <p>{inner}</p>"

    def _render_list(self, b: dict) -> str:
        tag = "ol" if b.get("ordered") else "ul"
        items_html = []
        for item in b.get("items", []):
            inner = self._render_inlines(item)
            items_html.append(f"        <li>{inner}</li>")
        return f'      <{tag}>\n' + "\n".join(items_html) + f'\n      </{tag}>'

    def _render_table(self, b: dict) -> str:
        lines = ["      <table>"]
        # Encabezado
        if b.get("header"):
            lines.append("        <thead><tr>")
            for cell in b["header"]:
                lines.append(f"          <th>{html_module.escape(cell)}</th>")
            lines.append("        </tr></thead>")
        # Cuerpo
        if b.get("rows"):
            lines.append("        <tbody>")
            for row in b["rows"]:
                lines.append("          <tr>")
                for cell in row:
                    lines.append(f"            <td>{html_module.escape(cell)}</td>")
                lines.append("          </tr>")
            lines.append("        </tbody>")
        lines.append("      </table>")
        return "\n".join(lines)

    def _render_div(self, b: dict) -> str:
        cls      = b.get("class", "")
        attr     = f' class="{html_module.escape(cls)}"' if cls else ""
        children = self._render_blocks(b.get("children", []))
        return f"      <div{attr}>\n{children}\n      </div>"

    def _render_code_block(self, b: dict) -> str:
        lang   = html_module.escape(b.get("language", ""))
        code   = html_module.escape(b.get("code", ""))
        badge  = f'<span class="lang-badge">{lang}</span>' if lang else ""
        return (
            f"      <pre>{badge}<code>{code}</code></pre>"
        )

    def _render_image(self, b: dict) -> str:
        src = html_module.escape(b.get("src", ""))
        alt = html_module.escape(b.get("alt", ""))
        return f'      <figure><img src="{src}" alt="{alt}"><figcaption>{alt}</figcaption></figure>'

    # Renderizado de nodos inline

    def _render_inlines(self, nodes: List[dict]) -> str:
        return "".join(self._render_inline(n) for n in nodes)

    def _render_inline(self, n: dict) -> str:
        t = n.get("type")
        if t == "TEXT":        return html_module.escape(n.get("value", ""))
        if t == "BOLD":        return f'<strong>{self._render_inlines(n.get("children",[]))}</strong>'
        if t == "ITALIC":      return f'<em>{self._render_inlines(n.get("children",[]))}</em>'
        if t == "INLINE_CODE": return f'<code>{html_module.escape(n.get("code",""))}</code>'
        if t == "LINK":
            href = html_module.escape(n.get("href", "#"))
            inner = self._render_inlines(n.get("children", []))
            return f'<a href="{href}" target="_blank" rel="noopener">{inner}</a>'
        if t == "SPAN":
            cls   = n.get("class", "")
            attr  = f' class="{html_module.escape(cls)}"' if cls else ""
            inner = self._render_inlines(n.get("children", []))
            return f"<span{attr}>{inner}</span>"
        return ""

    # Utilidades

    def _slugify(self, text: str) -> str:
        import re
        slug = re.sub(r"[^\w\s-]", "", text.lower())
        slug = re.sub(r"[\s_]+", "-", slug).strip("-")
        count = self._slug_counter.get(slug, 0)
        self._slug_counter[slug] = count + 1
        return slug if count == 0 else f"{slug}-{count}"
