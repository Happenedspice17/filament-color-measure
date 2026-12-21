Pieza patrón imprimible: tablero con 8 lugares numerados y ventana de referencia.

# Pieza patrón

<p align="center"><img src="salida/tablero_patron.png" alt="Tablero patrón visto desde arriba" width="640"></p>

El tablero sostiene hasta 8 muestras cuadradas de filamento y un pedazo de hoja blanca o tarjeta gris en la ventana **REF**. Así todas las fotos tienen la misma posición, el mismo fondo y la referencia siempre al lado.

> La pieza **no garantiza** que el color salga fiel. Solo ordena la posición y la presentación. La corrección real viene de la **referencia** que marcas en la app.

## Medidas

| | Tablero | Muestra |
|---|---|---|
| Tamaño | 140 × 72 × 3 mm, esquinas redondeadas (r 4 mm) | 20 × 20 × 2.4 mm, esquinas redondeadas |
| Lugares | 8 huecos numerados (4 × 2) de 20.6 × 20.6 mm, 1.6 mm de hondo | — |
| Para sacar la muestra | Hoyo pasante de 6 mm en el centro de cada hueco: empuja desde abajo | Sobresale 0.8 mm del tablero para tomarla |
| Referencia | Ventana **REF** de 24 × 58 mm, 0.8 mm de hondo, con muesca para levantar el papel | — |
| Otros | Números y "REF" grabados 0.6 mm | Hoyo de 4 mm en una esquina para colgarla del carrete |
| Material aprox. | ~29 g de PLA si fuera macizo (con 15 % de relleno, menos) | ~1.1 g |

<p align="center"><img src="salida/muestra_20mm.png" alt="Muestra de 20 mm vista desde arriba" width="220"></p>

## Archivos

| Archivo | Para qué |
|---|---|
| [`salida/tablero_patron.stl`](salida/tablero_patron.stl) | Imprimir el tablero |
| [`salida/muestra_20mm.stl`](salida/muestra_20mm.stl) | Imprimir una muestra (una por filamento) |
| [`salida/tablero_patron.step`](salida/tablero_patron.step) · [`salida/muestra_20mm.step`](salida/muestra_20mm.step) | Abrir y modificar en un programa CAD (Fusion 360, FreeCAD, Onshape…) |
| [`salida/tablero_patron.png`](salida/tablero_patron.png) · [`salida/muestra_20mm.png`](salida/muestra_20mm.png) | Vistas desde arriba |
| [`patron.py`](patron.py) | Fuente paramétrica (CadQuery): de aquí salen todos los archivos de arriba |

Las mallas se revisaron: están cerradas, con la base plana en z = 0 y sin voladizos. La prueba de impresión real queda pendiente en impresora.

## Cómo imprimir
**Orientación:** plana, tal como viene el STL (la cara grabada hacia arriba). **Sin soportes.**

| | Tablero | Muestras |
|---|---|---|
| Material | PLA **gris o negro mate**: fondo neutro que no tiñe la foto | El filamento que quieres medir |
| Altura de capa | 0.2 mm | 0.2 mm |
| Paredes | 3 | 4 (o 100 % de relleno) |
| Relleno | 15 % | 100 % (o 4 paredes) |
| Planchado (ironing) | No hace falta | **No**: da brillo y cambia la lectura |
| Importante | — | La **cara de arriba** es la que se mide. Usa **la misma configuración** para todas las muestras. |

## Cómo usarla
1. Imprime el tablero y una muestra de cada filamento.
2. Pon cada muestra en un hueco numerado (1 a 8). Anota qué filamento va en cada número.
3. Corta un pedazo de hoja blanca de 24 × 58 mm (o usa una tarjeta gris 18 %) y ponlo en la ventana **REF**. La muesca de abajo sirve para sacarlo.
4. Toma la foto **desde arriba**, con luz de día indirecta, sin flash y sin sombras.
5. En la app marca cada muestra (modo **1 · Filamento**) y la ventana REF (modo **2 · Referencia blanca**), y guarda cada medición con el número o el nombre del filamento.
6. Para sacar una muestra, empújala desde abajo por el hoyo del centro. Cuélgala del carrete por su hoyo de 4 mm para no confundirte.

## Cambiar medidas
Todas las medidas están al principio de [`patron.py`](patron.py) (en mm):

| Variable | Valor | Qué cambia |
|---|---|---|
| `LARGO, ANCHO, ALTO` | 140, 72, 3 | Tamaño del tablero |
| `RADIO` | 4 | Redondeo de las esquinas |
| `COLS, FILAS` | 4, 2 | Cuántos lugares |
| `LADO_MUESTRA` | 20 | Lado de la muestra cuadrada |
| `HOLGURA` | 0.3 | Juego por lado del hueco (sube a 0.4 si las muestras no entran) |
| `PROF_HUECO` | 1.6 | Profundidad del hueco |
| `HOYO_EMPUJE` | 6 | Hoyo para sacar la muestra |
| `SEP`, `MARGEN` | 5, 6 | Separación entre huecos y margen al borde |
| `TEXTO_ALTO, TEXTO_PROF` | 5, 0.6 | Números grabados |
| `REF_ANCHO, REF_LARGO, REF_PROF` | 24, 58, 0.8 | Ventana de referencia |
| `MUESTRA_ESPESOR, MUESTRA_HOYO` | 2.4, 4 | Grosor de la muestra y su hoyo para colgar |

Después de cambiar algo, rehaz los archivos:

```bash
python3 -m pip install cadquery trimesh matplotlib   # una sola vez
python3 tools/fcs.py pieza                            # o: python3 pieza/patron.py
```

El script reescribe los STL, STEP y PNG de `salida/` e imprime las medidas, si la malla está cerrada y el peso aproximado. Si cambias `COLS`, `FILAS` o los tamaños, revisa la vista PNG: el tablero no se agranda solo para que quepa todo.

## Límites
- La luz, la cámara y el procesado del teléfono cambian el color; la pieza no lo evita.
- La hoja blanca da una corrección **aproximada**; una tarjeta gris comercial es mejor.
- Filamentos **seda, metálicos, brillantina o translúcidos** dan lecturas poco confiables, con o sin pieza.
- Una muestra impresa con otra configuración (capa, relleno, planchado) puede verse distinta del mismo filamento.
