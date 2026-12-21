Pruebas de la matemática de color (JS) y de la CLI (Python).

| Comando | Qué prueba |
|---|---|
| `node tests/color.test.js` | `app/color.js`: Lab, balance de blancos, avisos, CSV/JSON |
| `python3 tools/fcs.py prueba` | CLI: corrección, avisos, ΔE2000 (Sharma), CSV/JSON ida y vuelta |
| `python3 tests/cruzado.py` | App y CLI dan el mismo HEX, Lab, avisos y CSV con los píxeles de `ejemplos/foto_ejemplo.jpg` (node + Pillow) |
