# AGENTS.md · instrucciones cortas para cualquier IA

Filament Color Scanner: mide el color de filamento 3D con una foto. HTML/CSS/JS sin dependencias + CLI en Python. Español de México.

## Lee solo esto primero
- `MAPA.md`: una línea por carpeta. Detalle: `python3 tools/mapa.py <carpeta>`; índice de un archivo con líneas: `mapa.py <archivo>` (lee solo ese rango); `mapa.py def <nombre>` · `mapa.py usa <texto>`. No recorras el repo con find/ls.
- No abras `pieza/salida/*.stl|.step`, `dist/`, `ejemplos/*.jpg` ni `docs/assets/`: son generados o binarios.
- Método de color: `app/color.js` (≈200 líneas). Interfaz: `app/app.js`. La CLI `tools/fcs.py` replica `color.js`.

## Tareas comunes → comando
| Pide | Haz |
|---|---|
| Medir una foto | `python3 tools/fcs.py mide foto.jpg --zona X,Y,W,H --ref X,Y,W,H [--tipo papel\|gris18\|blanco_pla] [--nombre N] [--anota f.json] [--json]` |
| Color más parecido | `python3 tools/fcs.py compara f.json --hex #RRGGBB` (ΔE2000) |
| Validar / convertir / resumir | `python3 tools/fcs.py valida f.json` · `convierte a.json b.csv` · `resumen f.json` |
| Rehacer la pieza | cambia constantes de `pieza/patron.py` → `python3 tools/fcs.py pieza` (necesita cadquery) |
| Versión de un archivo | `python3 tools/empaqueta.py` → `dist/filament-color-scanner.html` |
| Pruebas | `node tests/color.test.js` · `python3 tools/fcs.py prueba` · `python3 tests/cruzado.py` |

## Reglas
1. Sin dependencias en `app/`: scripts clásicos, sin módulos ES, sin `fetch`, sin CDN, sin `alert/confirm/prompt`. Debe funcionar en `file://`, GitHub Pages y Claude Artifact.
2. Si cambias el método de color, cambia `app/color.js` **y** `tools/fcs.py`, y corre `tests/cruzado.py` (deben dar el mismo HEX).
3. Tras cambiar `app/`: `python3 tools/empaqueta.py`. Tras crear o mover archivos: `python3 tools/mapa.py`.
4. Nada sale del dispositivo: sin telemetría ni servidores. Los colores son estimaciones, no espectrofotómetro.
5. Salidas de scripts cortas; no imprimas archivos completos.

## Formatos
JSON: `{project, version, exported, note, measurements:[{name, hex, rgb{r,g,b}, lab{l,a,b}, date, time, whiteBalance, warnings[]}]}`.
CSV (UTF-8 con BOM): `Nombre,HEX,R,G,B,L,a,b,Fecha`; nombres que empiezan con `= + - @` llevan `'` delante.
