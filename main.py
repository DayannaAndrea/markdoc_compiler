"""
main.py = Interfaz de línea de comandos del Compilador MarkDoc

Uso:
    python main.py <archivo.markdoc>            # compilar a HTML
    python main.py <archivo.markdoc> -o out.html
    python main.py <archivo.markdoc> --tokens   # mostrar tokens
    python main.py <archivo.markdoc> --ast      # mostrar AST
    python main.py <archivo.markdoc> --ir       # mostrar IR (JSON)
    python main.py <archivo.markdoc> --all      # mostrar todo
    python main.py --demo                       # compilar ejemplo embebido
"""

import sys
import os
import json
import argparse

# Asegura que el paquete markdoc sea importable
sys.path.insert(0, os.path.dirname(__file__))
from markdoc import Compiler

SEP = "─" * 72

def banner():
    print(f"""
{SEP}
Compilador MarkDoc Proyecto Final
{SEP}
          """)

def print_section(title: str, content: str):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)
    print(content)

def main():
    parser = argparse.ArgumentParser(
        description="Compilador MarkDoc → HTML",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    parser.add_argument("source", nargs="?", help="Archivo .markdoc a compilar")
    parser.add_argument("-o", "--output",   metavar="FILE",
                        help="Archivo HTML de salida (default: mismo nombre .html)")
    parser.add_argument("--tokens",  action="store_true", help="Mostrar tabla de tokens")
    parser.add_argument("--ast",     action="store_true", help="Mostrar el AST")
    parser.add_argument("--ir",      action="store_true", help="Mostrar la IR (JSON)")
    parser.add_argument("--all",     action="store_true", help="Mostrar tokens + AST + IR")
    parser.add_argument("--demo",    action="store_true", help="Compilar documento de ejemplo")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="Mostrar progreso de cada fase")
    args = parser.parse_args()

    banner()

    # ── Determinar el código fuente
    if args.demo:
        source   = DEMO_SOURCE
        out_path = "demo_output.html"
        print("Modo DEMO: compilando documento de ejemplo integrado.\n")
    elif args.source:
        if not os.path.exists(args.source):
            print(f"X Archivo no encontrado: {args.source}")
            sys.exit(1)
        with open(args.source, encoding="utf-8") as f:
            source = f.read()
        base     = os.path.splitext(args.source)[0]
        out_path = args.output or f"{base}.html"
    else:
        parser.print_help()
        sys.exit(0)

    # Compilar
    compiler = Compiler(verbose=args.verbose)
    result   = compiler.compile(source)

    # Resultado
    if not result.success:
        print(f"\n X = ERROR EN FASE [{result.error_phase}]")
        print(f"   {result.error}\n")
        sys.exit(1)

    print(f"  OK!! = Compilación exitosa en {result.elapsed_ms:.1f} ms")
    print(f"   Líneas fuente : {result.source_lines}")
    print(f"   Tokens        : {result.token_count}")
    print(f"   Advertencias  : {len(result.warnings)}")

    if result.warnings:
        print("\n  Advertencias semánticas:")
        for w in result.warnings:
            print(f"   ¡¡ADVERTENCIA!!  {w}")

    # Mostrar tokens
    if args.tokens or args.all:
        rows = "\n".join(f"  {i+1:4d}. {t}" for i, t in enumerate(result.tokens))
        print_section("TOKENS", rows)

    # Mostrar AST
    if args.ast or args.all:
        print_section("ÁRBOL DE SINTAXIS ABSTRACTA (AST)", result.ast_tree)

    # Mostrar IR
    if args.ir or args.all:
        ir_json = json.dumps(result.ir, ensure_ascii=False, indent=2)
        print_section("REPRESENTACIÓN INTERMEDIA (IR / JSON)", ir_json)

    # Guardar HTML
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(result.html)
    print(f"\n  OK!! =  HTML generado → {out_path}")
    print(f"   Tamaño: {len(result.html):,} bytes\n")


# Documento de ejemplo embebido (usado con --demo)
DEMO_SOURCE = """\
// Documento de demostración del lenguaje MarkDoc
// Este archivo es procesado por el compilador y transformado a HTML

@page "Guía de Python para Principiantes"
@style theme="light" font="sans-serif"

# Introducción a Python

## ¿Qué es Python?

@para {
  Python es un lenguaje de programación @bold{interpretado} y de @italic{alto nivel},
  conocido por su sintaxis limpia y legible. Fue creado por
  @link["https://es.wikipedia.org/wiki/Guido_van_Rossum"]{Guido van Rossum}
  en 1991.
}

## Características Principales

@list {
  - Sintaxis @bold{simple y legible}
  - Tipado @italic{dinámico}
  - Gran ecosistema de @bold{bibliotecas}
  - Comunidad @italic{activa y grande}
  - Multiplataforma: @span[highlight]{Windows, macOS, Linux}
}

## Versiones Importantes

@table {
  | Versión  | Año  | Novedad Principal         |
  | Python 2 | 2000 | Recolector de basura       |
  | Python 3 | 2008 | Unicode nativo             |
  | 3.10     | 2021 | Match-case (pattern match) |
  | 3.12     | 2023 | Mejoras de rendimiento     |
}

@hr

## Tu Primer Programa

@para {
  El clásico @code{Hello, World!} en Python es extremadamente sencillo:
}

@code[python] {
  print("¡Hola, Mundo!")
  nombre = input("¿Cómo te llamas? ")
  print(f"Bienvenido, {nombre}!")
}

## Variables y Tipos de Datos

@para {
  Python tiene los siguientes tipos de datos fundamentales:
}

@olist {
  - @bold{int} – números enteros: @code{x = 42}
  - @bold{float} – números decimales: @code{pi = 3.14}
  - @bold{str} – cadenas de texto: @code{nombre = "Python"}
  - @bold{bool} – valores lógicos: @code{activo = True}
  - @bold{list} – listas mutables: @code{colores = ["rojo", "verde"]}
}

@hr

## Conclusión

@div[highlight] {
  @para {
    Python es una excelente opción tanto para @bold{principiantes}
    como para @bold{profesionales}. Su versatilidad lo hace ideal
    para desarrollo web, ciencia de datos, inteligencia artificial
    y automatización.
  }
}

@img["https://www.python.org/static/community_logos/python-logo.png"] "Logo oficial de Python"
"""

if __name__ == "__main__":
    main()
