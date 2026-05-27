# Compilador MarkDoc - HTML
**Proyecto Final — Diseño de Compiladores**

---

## Descripción del Lenguaje

**MarkDoc** es un lenguaje de marcado original, creado para este proyecto, que permite escribir documentos estructurados y compilarlos a HTML5. Su sintaxis se basa en **directivas `@`**, **encabezados `#`** y **bloques `{}`**, logrando un equilibrio entre legibilidad y expresividad.

---

## Arquitectura del Compilador

El compilador implementa las **5 fases clásicas** de compilación:

![alt text](image.png)


## Estructura del Proyecto

```
markdoc_compiler/
├── markdoc/
│   ├── __init__.py     — Exportaciones del paquete
│   ├── tokens.py       — Definición de tipos de tokens (TT, Token)
│   ├── lexer.py        — Analizador léxico (tokenizador)
│   ├── ast_nodes.py    — Nodos del AST (20+ clases de nodos)
│   ├── parser.py       — Parser descendente recursivo
│   ├── semantic.py     — Analizador semántico y validador
│   ├── ir.py           — Generador de Representación Intermedia
│   └── codegen.py      — Generador de código HTML5
├── main.py             — Interfaz CLI del compilador
└── ejemplo.markdoc     — Documento de referencia completo
```

---

## Sintaxis del Lenguaje MarkDoc

### Declaraciones de documento

```markdoc
// Comentario de línea

@page "Título del Documento"
@style theme="dark" font="sans-serif"
```

Temas disponibles: `light`, `dark`, `sepia`  
Fuentes: `sans-serif`, `serif`, `mono`

### Encabezados

```markdoc
# Título H1
## Sección H2
### Subsección H3
```

### Párrafos y texto

```markdoc
@para {
  Texto con @bold{negrita}, @italic{cursiva} e
  @link["https://example.com"]{hipervínculos}.
  También código inline: @code{variable = 42}
}
```

### Listas

```markdoc
@list {
  - Elemento sin orden
  - Otro con @bold{énfasis}
}

@olist {
  - Paso 1 numerado
  - Paso 2 numerado
}
```

### Tablas

```markdoc
@table {
  | Columna 1 | Columna 2 | Columna 3 |
  | Dato A    | Dato B    | Dato C    |
  | Dato D    | Dato E    | Dato F    |
}
```
*La primera fila se convierte automáticamente en encabezado `<thead>`.*

### Bloques de código

```markdoc
@code[python] {
  def hola():
      print("¡Hola Mundo!")
}
```

### Contenedores `@div`

```markdoc
@div[note] {
  @para { Nota importante aquí. }
}
```
Clases predefinidas: `highlight`, `note`, `warning`, `container`

### Imagen y separador

```markdoc
@img["https://example.com/img.jpg"] "Texto alternativo"

@hr
```

---

## Uso por Línea de Comandos

### Compilar un archivo

```bash
python main.py documento.markdoc
python main.py documento.markdoc -o salida.html
```

### Modo demo (documento embebido)

```bash
python main.py --demo
```

### Inspeccionar fases del compilador

```bash
# Ver los tokens generados (Fase 1)
python main.py documento.markdoc --tokens

# Ver el AST (Fase 2)
python main.py documento.markdoc --ast

# Ver la IR en JSON (Fase 4)
python main.py documento.markdoc --ir

# Ver todo + verbose
python main.py documento.markdoc --all --verbose
```

---

## Ejemplo de Salida por Fase

### Fase 1 — Tokens (extracto)

```
Token(AT_PARA      | '@para'                        | L11:C1)
Token(LBRACE       | '{'                            | L11:C7)
Token(TEXT         | 'Python es un lenguaje'        | L12:C3)
Token(AT_BOLD      | '@bold'                        | L12:C41)
Token(LBRACE       | '{'                            | L12:C46)
Token(TEXT         | 'interpretado'                 | L12:C47)
Token(RBRACE       | '}'                            | L12:C59)
```

### Fase 2 — AST (extracto)

```
Program(title='Guía de Python', styles={'theme': 'light'})
  Heading(h1, 'Introducción a Python')
  Paragraph
    Text('Python es un lenguaje ')
    Bold
      Text('interpretado')
    Text(' y de ')
    Italic
      Text('alto nivel')
```

### Fase 4 — Representación Intermedia (extracto)

```json
{
  "type": "DOCUMENT",
  "meta": { "title": "Guía de Python", "theme": "light" },
  "body": [
    { "type": "HEADING", "level": 1, "text": "Introducción a Python" },
    {
      "type": "PARAGRAPH",
      "children": [
        { "type": "TEXT", "value": "Python es un lenguaje " },
        { "type": "BOLD", "children": [
            { "type": "TEXT", "value": "interpretado" }
        ]}
      ]
    }
  ]
}
```

---

## Validaciones Semánticas

El analizador semántico verifica:

| Regla | Tipo |
|-------|------|
| Encabezados no vacíos | Error crítico |
| Listas con al menos un ítem | Error crítico |
| Tablas rectangulares (columnas uniformes) | Error crítico |
| `@link` con href no vacío | Error crítico |
| `@img` con src no vacío | Error crítico |
| Documento sin contenido | Advertencia |
| Párrafos vacíos | Advertencia |
| Saltos de nivel de encabezado (H1 → H3) | Advertencia |
| `@img` sin alt-text | Advertencia |

---

## Uso como Librería Python

```python
from markdoc import Compiler

compiler = Compiler(verbose=True)
result   = compiler.compile(open("doc.markdoc").read())

if result.success:
    print(result.html)          # HTML final
    print(result.ast_tree)      # Árbol visual del AST
    print(result.ir)            # IR como dict Python
    print(result.warnings)      # Lista de advertencias
else:
    print(f"Error en fase {result.error_phase}: {result.error}")
```

---

## Tokens Reconocidos (21 tipos)

| Token | Ejemplo | Descripción |
|-------|---------|-------------|
| `AT_PAGE` | `@page` | Declara el documento |
| `AT_STYLE` | `@style` | Configura estilo |
| `AT_PARA` | `@para` | Párrafo |
| `AT_LIST` / `AT_OLIST` | `@list` | Listas |
| `AT_TABLE` | `@table` | Tabla |
| `AT_DIV` | `@div` | Contenedor |
| `AT_CODE` | `@code` | Código |
| `AT_HR` | `@hr` | Separador |
| `AT_IMG` | `@img` | Imagen |
| `AT_BOLD` | `@bold` | Negrita inline |
| `AT_ITALIC` | `@italic` | Cursiva inline |
| `AT_LINK` | `@link` | Enlace inline |
| `AT_SPAN` | `@span` | Span inline |
| `H1/H2/H3` | `# ##` | Encabezados |
| `LBRACE/RBRACE` | `{ }` | Delimitadores de bloque |
| `LBRACKET/RBRACKET` | `[ ]` | Argumentos |
| `PIPE` | `\|` | Separador de tabla |
| `DASH` | `-` | Ítem de lista |
| `STRING` | `"texto"` | Cadena literal |
| `TEXT` | texto libre | Contenido de texto |
| `COMMENT` | `// ...` | Comentario |

---

*Proyecto Final de Compiladores*
