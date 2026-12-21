#!/usr/bin/env python3
"""Junta app/ (HTML + CSS + JS) en un solo archivo: dist/filament-color-scanner.html.

Ese archivo se abre solo (descargado en el teléfono, en una memoria USB o pegado como Claude Artifact).
Uso: python3 tools/empaqueta.py [--revisa]   (--revisa falla si dist/ no está al día; lo usa el CI)
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
APP = RAIZ / "app"
SAL = RAIZ / "dist" / "filament-color-scanner.html"


def arma():
    html = (APP / "index.html").read_text(encoding="utf-8")
    css = (APP / "styles.css").read_text(encoding="utf-8")
    html = html.replace('<link rel="stylesheet" href="styles.css">', "<style>\n" + css + "</style>")
    for js in ("color.js", "app.js"):
        codigo = (APP / js).read_text(encoding="utf-8").replace("</script", "<\\/script")
        html = html.replace(f'<script src="{js}"></script>', f"<script>\n{codigo}</script>")
    if re.search(r'(src|href)="(?!https?:|data:|#)[^"]+\.(js|css)"', html):
        sys.exit("Quedó un archivo sin incrustar")
    return html


def main():
    html = arma()
    if "--revisa" in sys.argv:
        if not SAL.exists() or SAL.read_text(encoding="utf-8") != html:
            sys.exit("dist/ no está al día: corre python3 tools/empaqueta.py")
        print("dist/ al día")
        return
    SAL.parent.mkdir(exist_ok=True)
    SAL.write_text(html, encoding="utf-8")
    print(f"{SAL.relative_to(RAIZ)}: {len(html) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
