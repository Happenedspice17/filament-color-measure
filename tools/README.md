Scripts de medición, empaquetado, foto de ejemplo y mapa del repo.


| Comando | Qué hace |
|---|---|
| `python3 tools/fcs.py mide foto.jpg --zona X,Y,W,H --ref X,Y,W,H [--tipo papel\|gris18\|blanco_pla] [--nombre ".."] [--anota a.json\|a.csv] [--json]` | Mide una zona (mismo método que la app; reduce a 1600 px y escala las zonas) |
| `python3 tools/fcs.py valida archivo.json\|.csv` | Revisa un archivo exportado |
| `python3 tools/fcs.py compara archivo.json --hex #RRGGBB` | 5 mediciones más parecidas (ΔE2000) |
| `python3 tools/fcs.py convierte entrada.json salida.csv` | JSON ↔ CSV (mismo CSV que la app) |
| `python3 tools/fcs.py resumen archivo.json` | Lista corta |
| `python3 tools/fcs.py pieza` | Rehace STL/STEP/PNG de la pieza (cadquery) |
| `python3 tools/fcs.py prueba` | Pruebas Python (+ JS si hay node) |
| `python3 tools/foto_ejemplo.py [--mide]` | Regenera `ejemplos/foto_ejemplo.jpg` (y sus mediciones) |
| `python3 tools/empaqueta.py [--revisa]` | Junta `app/` en `dist/filament-color-scanner.html` (un solo archivo) |
| `python3 tools/mapa.py [carpeta\|archivo]` | Regenera `MAPA.md`, detalle de carpeta o índice de archivo con líneas |
| `python3 tools/mapa.py def <nombre>` · `usa <texto>` · `costo` | Dónde se define · quién lo menciona · contexto fijo para IAs |

Solo `mide` y `foto_ejemplo.py` necesitan Pillow; `pieza` necesita cadquery. Lo demás es biblioteca estándar.
