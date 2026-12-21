Foto de ejemplo y su medición para probar la app y la CLI.

# Ejemplos

`foto_ejemplo.jpg` es **sintética** (1600 × 1000, la genera `python3 tools/foto_ejemplo.py`, semilla fija): fondo gris oscuro, hoja blanca a la derecha y 4 muestras con sombra, luz cálida con degradado, ruido, líneas de capa y reflejos en el rojo y el azul.

## Zonas (X,Y,W,H en píxeles de la foto)

| Zona | X,Y,W,H | Color real (sRGB) | Sin referencia | Con referencia (papel) |
|---|---|---|---|---|
| PLA rojo | `185,205,170,170` | #C4262A | #B7211F | **#C6292F** |
| PLA azul | `505,205,170,170` | #2054BA | #1E498A | **#2157C1** |
| PLA verde | `185,585,170,170` | #2C964A | #267932 | **#2A8F49** |
| PLA amarillo | `505,585,170,170` | #E2C22A | #CBA01D | **#DBBC2D** |
| Hoja (referencia) | `1060,200,360,600` | — | — | — |

## Salida de `fcs.py mide` (con referencia)

```
$ python3 tools/fcs.py mide ejemplos/foto_ejemplo.jpg --zona 185,205,170,170 --ref 1060,200,360,600 --nombre "PLA rojo"
PLA rojo: #C6292F  RGB (198, 41, 47)  Lab (43.8, 60.2, 36.3)  con referencia · 21422 px
  aviso: Hay reflejos o zonas quemadas (7 %). Se descartaron, pero conviene evitar la luz directa.
  info: La referencia salió con mucho tinte: la luz es muy cálida o fría. Se corrigió, pero una luz neutra da mejores resultados.
PLA azul: #2157C1  RGB (33, 87, 193)  Lab (39.6, 22.3, -60.3)  con referencia · 22322 px
  aviso: Hay reflejos o zonas quemadas (3 %). Se descartaron, pero conviene evitar la luz directa.
  info: (tinte de la referencia, igual que arriba)
PLA verde: #2A8F49  RGB (42, 143, 73)  Lab (52.5, -44.7, 28.9)  con referencia · 23120 px
  info: (tinte de la referencia)
PLA amarillo: #DBBC2D  RGB (219, 188, 45)  Lab (76.9, -2.9, 70.4)  con referencia · 23120 px
  info: (tinte de la referencia)
```

Las cuatro están en `mediciones_ejemplo.json` y `mediciones_ejemplo.csv` (fecha fija 2026-12-21). Rehacer todo: `python3 tools/foto_ejemplo.py --mide`. Revisar: `python3 tools/fcs.py valida ejemplos/mediciones_ejemplo.json`.
