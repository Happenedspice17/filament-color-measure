<div align="center">

<img src="docs/assets/banner.svg" alt="Filament Color Scanner: mide el color de tus filamentos 3D con una foto" width="100%">

# Filament Color Scanner

### Mide el color de tus filamentos de impresión 3D con una foto del teléfono. Gratis, sin cuenta y sin subir nada.

![CI](https://github.com/Happenedspice17/filament-color-measure/actions/workflows/ci.yml/badge.svg)
![Licencia MIT](https://img.shields.io/badge/licencia-MIT-ff4f00?style=for-the-badge)
![Sin dependencias](https://img.shields.io/badge/dependencias-ninguna-2ea44f?style=for-the-badge)
![Funciona sin internet](https://img.shields.io/badge/funciona-sin_internet-0ea5e9?style=for-the-badge)
![Privacidad local](https://img.shields.io/badge/privacidad-local-555555?style=for-the-badge)
![PLA / PETG](https://img.shields.io/badge/filamento-PLA_%2F_PETG-6A3FA0?style=for-the-badge)
![Hecho en México](https://img.shields.io/badge/hecho_en-M%C3%A9xico-006847?style=for-the-badge)

**[Abrir la app](app/index.html)** · **[Manual paso a paso](MANUAL.md)** · **[Pieza patrón](pieza/README.md)** · **[Contribuir](CONTRIBUTING.md)**

</div>

---

## Índice
- [Qué es](#qué-es)
- [Para qué sirve](#para-qué-sirve)
- [Cómo usarlo en 5 pasos](#cómo-usarlo-en-5-pasos)
- [Capturas](#capturas)
- [Descargar y abrir](#descargar-y-abrir)
- [Guardar y exportar](#guardar-y-exportar)
- [Pieza patrón](#pieza-patrón)
- [Qué tan exacto es](#qué-tan-exacto-es)
- [Privacidad](#privacidad)
- [Publicar gratis en GitHub Pages](#publicar-gratis-en-github-pages)
- [Datos y scripts](#datos-y-scripts)
- [Preguntas frecuentes](#preguntas-frecuentes)
- [Estructura del repo](#estructura-del-repo)
- [Contribuir](#contribuir)
- [Licencia](#licencia)

## Qué es
**Filament Color Scanner** es una página web que mide el color de un filamento a partir de una foto. Tomas la foto con el teléfono, marcas el filamento y una hoja blanca, y la app te da el color en **HEX**, **RGB** y **CIELAB**. Cada medición se guarda como una tarjeta de color que puedes nombrar y exportar a **JSON** o **CSV**.

No hay que instalar nada ni crear cuenta: es HTML, CSS y JavaScript sin librerías. Funciona abriendo el archivo con doble clic (sin internet), desde GitHub Pages o como Claude Artifact. Todo el cálculo se hace en tu dispositivo.

Viene con una **pieza patrón imprimible** (tablero con 8 lugares numerados y una ventana para la referencia) para que tus fotos salgan siempre igual de ordenadas.

## Para qué sirve
- Tener un **catálogo de colores** de tus carretes con su código HEX, para mostrarlo a clientes o elegir combinaciones.
- **Comparar** dos marcas o dos lotes del "mismo" color.
- Pasar el color de un filamento a un programa de diseño o a una página web.
- Llevar un registro en **Excel o Google Sheets** de los filamentos que tienes.

> No sustituye a un espectrofotómetro. Da una **estimación** buena para comparar y catalogar; mira [Qué tan exacto es](#qué-tan-exacto-es).

## Cómo usarlo en 5 pasos
1. **Abre la app**: `app/index.html` (o `dist/filament-color-scanner.html`) con doble clic; si el repo tiene GitHub Pages activo, también su enlace en el teléfono.
2. **Toma o sube la foto**: botón **Tomar foto** (abre la cámara del teléfono) o **Subir foto**. Pon el filamento junto a una hoja blanca, con luz de día indirecta y sin flash.
3. **Marca el filamento**: con el modo **1 · Filamento**, arrastra un rectángulo sobre una parte plana del filamento. Un toque marca un cuadro pequeño; arrastra el cuadro para moverlo.
4. **Marca la referencia**: cambia a **2 · Referencia blanca**, arrastra sobre la hoja blanca y elige el tipo en **Referencia** (hoja blanca, tarjeta gris 18 % o pieza en PLA blanco). Así se corrige el tono de la luz.
5. **Guarda**: escribe un nombre (opcional) y toca **Guardar medición**. La tarjeta aparece en **Mis mediciones**; descárgala en JSON o CSV.

```mermaid
flowchart LR
  A["Foto<br/>(cámara o archivo)"] --> B["Zonas marcadas<br/>filamento + referencia"]
  B --> C["Mediana recortada<br/>en RGB lineal"]
  C --> D["Balance de blancos<br/>von Kries con la referencia"]
  D --> E["HEX · RGB · CIELAB<br/>(D65, sRGB)"]
  E --> F["Tarjeta en<br/>Mis mediciones"]
  F --> G["JSON / CSV<br/>descargar o copiar"]
```

**Cómo calcula el color**
- La foto se reduce a 1600 px por lado como máximo para trabajar rápido.
- De cada zona descarta los píxeles **quemados** (algún canal ≥ 250) y **negros** (todos ≤ 4), y luego el **10 % más claro y el 10 % más oscuro** (reflejos y sombras).
- Con lo que queda toma la **mediana por canal en RGB lineal**.
- Si marcaste referencia, calcula unas ganancias por canal para llevar la referencia a su valor conocido (hoja blanca L\* 95, PLA blanco L\* 93, tarjeta gris L\* 50) y las aplica al filamento (**balance de blancos von Kries**).
- Convierte a **CIELAB** suponiendo que la foto está en sRGB con blanco D65.

**Avisos que te puede dar**

| Aviso | Qué significa |
|---|---|
| Zona pequeña | Marcaste poca superficie; el resultado puede variar. |
| Reflejos o zonas quemadas | Más de 3 % de la zona estaba quemada; se descartó, pero conviene evitar luz directa. |
| El color no es parejo | Hay sombra, brillo o textura en la zona. |
| Sin referencia blanca | El color no se corrigió por la luz. |
| Referencia quemada, vacía, no pareja o con mucho tinte | La foto está sobreexpuesta o la luz es muy cálida/fría. |
| Referencia oscura | Quizá elegiste mal el tipo de referencia. |
| Muestra más clara que la referencia | El resultado se recortó; la referencia debe ser lo más claro. |
| Poca resolución | La foto mide menos de 600 px por lado. |

## Capturas

| Escritorio | Teléfono |
|---|---|
| <img src="docs/capturas/escritorio.png" alt="La app en una computadora" width="560"> | <img src="docs/capturas/movil.png" alt="La app en un teléfono" width="260"> |

## Descargar y abrir
**Sin GitHub y sin instalar nada:**
1. En esta página, botón verde **Code** → **Download ZIP**.
2. Descomprime el ZIP.
3. Entra a la carpeta `app/` y abre `index.html` con doble clic (Chrome, Edge, Firefox o Safari).

**Más fácil: un solo archivo.** [`dist/filament-color-scanner.html`](dist/filament-color-scanner.html) es la app completa en un archivo (≈40 KB): descárgalo y ábrelo, en la computadora o en el teléfono. También se puede pegar tal cual como Claude Artifact.

Si usas la carpeta `app/`, deja juntos sus cuatro archivos (`index.html`, `styles.css`, `color.js`, `app.js`): la página los necesita a todos. En el teléfono es más fácil usar el enlace de [GitHub Pages](#publicar-gratis-en-github-pages). El [Manual](MANUAL.md) lo explica con más detalle para Windows, Mac y teléfono.

**Con git:**
```bash
git clone https://github.com/Happenedspice17/filament-color-measure.git
cd filament-color-measure
# abre app/index.html en tu navegador
```

## Guardar y exportar
Las mediciones se guardan **en este navegador** (localStorage). Si borras los datos del navegador o cambias de dispositivo, se pierden: descárgalas.

| Botón | Qué hace |
|---|---|
| **Guardar medición** | Agrega una tarjeta con nombre, color, fecha y si usó referencia. |
| Nombre en la tarjeta | Se puede editar ahí mismo. |
| **Eliminar** | Borra la tarjeta; aparece **Deshacer** unos segundos. |
| **Descargar JSON / CSV** | Archivo `colores-filamento-AAAA-MM-DD.json` o `.csv`. |
| **Copiar JSON / CSV** | Copia el texto para pegarlo en Notas, un correo o una hoja de cálculo. |
| **Importar JSON** | Carga un JSON exportado antes (no duplica las que ya están). |
| **Vaciar** | Pide tocar otra vez para confirmar y deja **Deshacer**. |

**JSON** (ejemplo real del formato):
```json
{
  "project": "Filament Color Scanner",
  "version": "1.0.0",
  "exported": "2026-12-21T18:05:02.120Z",
  "note": "Estimaciones digitales a partir de fotos; no son mediciones espectrofotométricas.",
  "measurements": [
    {
      "name": "PLA rojo mate",
      "hex": "#C8242B",
      "rgb": { "r": 200, "g": 36, "b": 43 },
      "lab": { "l": 43.8, "a": 62, "b": 38.8 },
      "date": "2026-12-21",
      "time": "2026-12-21T18:04:11.512Z",
      "whiteBalance": { "referencia": "papel", "ganancias": [0.9132, 1.0418, 1.3377] },
      "warnings": []
    }
  ]
}
```

**CSV**: columnas `Nombre,HEX,R,G,B,L,a,b,Fecha`, separadas por coma, con BOM UTF-8 para que Excel lea bien los acentos.
```csv
Nombre,HEX,R,G,B,L,a,b,Fecha
PLA rojo mate,#C8242B,200,36,43,43.8,62,38.8,2026-12-21
```

> **Dentro de Claude (Artifact)**, descargar un archivo le pide permiso al dueño, y quien abre un enlace compartido no puede descargar. Por eso existen los botones **Copiar**: siempre funcionan.

## Pieza patrón
Tablero imprimible con 8 lugares numerados para muestras de 20 × 20 mm y una ventana **REF** para un pedazo de hoja blanca o una tarjeta gris. Sirve para que todas las fotos tengan la misma posición y el mismo fondo.

<p align="center"><img src="pieza/salida/tablero_patron.png" alt="Tablero patrón visto desde arriba" width="640"></p>

| Pieza | Medidas | Material aprox. | Archivos |
|---|---|---|---|
| Tablero | 140 × 72 × 3 mm, 8 huecos de 20.6 mm (1.6 mm de hondo, hoyo de 6 mm para empujar desde abajo), ventana REF 24 × 58 × 0.8 mm con muesca | ~29 g de PLA si fuera macizo | [STL](pieza/salida/tablero_patron.stl) · [STEP](pieza/salida/tablero_patron.step) |
| Muestra | 20 × 20 × 2.4 mm, hoyo de 4 mm en una esquina para colgarla del carrete | ~1.1 g | [STL](pieza/salida/muestra_20mm.stl) · [STEP](pieza/salida/muestra_20mm.step) |

**Cómo imprimir** (plano, sin soportes)

| | Tablero | Muestras |
|---|---|---|
| Material | PLA **gris o negro mate** (fondo neutro que no tiñe) | El filamento que quieres medir |
| Altura de capa | 0.2 mm | 0.2 mm |
| Paredes / relleno | 3 paredes, 15 % | 100 % de relleno o 4 paredes |
| Planchado (ironing) | No hace falta | **No**: da brillo |
| Nota | — | La cara de arriba es la que se mide. Usa la misma configuración en todas. |

Fuente paramétrica en [`pieza/patron.py`](pieza/patron.py) (CadQuery). Detalles en [pieza/README.md](pieza/README.md).

> La pieza **no garantiza** que el color salga fiel: solo ordena la posición y la presentación. La corrección real viene de la referencia.

## Qué tan exacto es
Es una **estimación digital**, no una medición de laboratorio.

- **Con referencia** el resultado mejora mucho. En la prueba sintética del repo (luz cálida, reflejos y sombras simulados) el color corregido queda a menos de 2 ΔE76 del real; sin referencia se aleja más de 5.
- **Hoja blanca** = corrección aproximada (cada papel es un poco distinto). **Tarjeta gris 18 % comercial** = mejor.
- Influyen **la luz**, **la cámara** y el **procesado automático del teléfono** (HDR, filtros, "embellecer").
- **Metamerismo**: dos filamentos pueden verse iguales con una luz y distintos con otra.
- Filamentos **seda, metálicos, brillantina, translúcidos o transparentes** dan resultados poco confiables: el color cambia según el ángulo y lo que hay detrás.
- CIELAB se calcula **suponiendo** que la foto es sRGB con blanco D65.
- Lo que ves en pantalla depende también de tu pantalla.

Úsalo para **comparar y catalogar**. Si necesitas igualar un color con precisión, compara con la muestra física.

## Privacidad
- La foto **no sale de tu dispositivo**: se procesa en el navegador.
- **Sin cuenta, sin servidores, sin cookies de rastreo, sin telemetría.**
- Las mediciones se guardan solo en tu navegador hasta que tú las descargas o copias.

## Publicar gratis en GitHub Pages
Con el repo público, GitHub puede servir la app como página web gratis. Resumen:

1. **Settings** → **Pages**.
2. **Source**: *Deploy from a branch*. **Branch**: `main`, carpeta `/ (root)`. **Save**.
3. Espera uno o dos minutos y abre **https://happenedspice17.github.io/filament-color-measure/**: el `index.html` de la raíz manda directo a la app (`/app/`).

Pasos completos y notas en [docs/GITHUB_PAGES.md](docs/GITHUB_PAGES.md). **No se activa solo**: alguien con permisos tiene que hacerlo.

## Datos y scripts
La app no necesita nada de esto. `tools/fcs.py` es para quien quiera trabajar desde la terminal con el mismo método de color que la app.

| Comando | Qué hace |
|---|---|
| `python3 tools/fcs.py mide foto.jpg --zona X,Y,W,H [--ref X,Y,W,H] [--tipo papel\|gris18\|blanco_pla] [--nombre "PLA rojo"] [--anota mediciones.json\|.csv] [--json]` | Mide una zona de una foto (píxeles de la foto original) y, con `--anota`, la agrega a un JSON o CSV. Necesita Pillow. |
| `python3 tools/fcs.py valida archivo.json\|archivo.csv` | Revisa un JSON o CSV exportado (HEX válido, HEX = RGB, rangos, fecha). |
| `python3 tools/fcs.py convierte entrada.json salida.csv` | Convierte JSON → CSV o CSV → JSON. |
| `python3 tools/fcs.py resumen archivo.json` | Lista corta: fecha, HEX y nombre. |
| `python3 tools/fcs.py compara archivo.json --hex #RRGGBB` | Las 5 mediciones más parecidas a un color (ΔE2000). |
| `python3 tools/empaqueta.py` | Junta `app/` en `dist/filament-color-scanner.html` (un solo archivo). |
| `python3 tools/fcs.py pieza` | Rehace los STL, STEP y PNG de la pieza patrón (necesita CadQuery). |
| `python3 tools/fcs.py prueba` | Pruebas de color en Python y, si hay Node, también en JavaScript. |
| `node tests/color.test.js` | Pruebas de la matemática de color de la app. |
| `python3 tests/cruzado.py` | Comprueba que app y CLI dan el mismo HEX, Lab y CSV (Node + Pillow). |
| `python3 tools/mapa.py [carpeta\|archivo]` | Regenera `MAPA.md`, o da el detalle de una carpeta o el índice de un archivo. |

```bash
python3 -m pip install pillow                      # solo para "mide"
python3 -m pip install cadquery trimesh matplotlib # solo para "pieza"
```

## Preguntas frecuentes
<details><summary><b>¿Necesito internet?</b></summary>
No. Descargando el ZIP y abriendo <code>app/index.html</code> funciona sin conexión. Solo necesitas internet para usar la versión de GitHub Pages.
</details>

<details><summary><b>¿Se suben mis fotos a algún lado?</b></summary>
No. Todo se calcula en tu navegador. No hay servidor ni cuenta.
</details>

<details><summary><b>¿Funciona en el teléfono?</b></summary>
Sí, en Android y iPhone con un navegador actualizado. <b>Tomar foto</b> abre la cámara del teléfono; en una computadora abre el selector de archivos. En el teléfono es más cómodo usar el enlace web que el ZIP.
</details>

<details><summary><b>¿Por qué el color no se ve igual que el carrete?</b></summary>
Por la luz, la cámara, el procesado del teléfono y tu pantalla. Marca siempre una referencia, usa luz de día indirecta y evita reflejos.
</details>

<details><summary><b>¿Hoja blanca o tarjeta gris?</b></summary>
La hoja blanca de impresora sirve y la tienes a la mano. Una tarjeta gris 18 % comercial es más confiable porque su color es conocido. Elige en <b>Referencia</b> la que usaste.
</details>

<details><summary><b>¿Dónde se guardan mis mediciones?</b></summary>
En el almacenamiento de ese navegador, en ese dispositivo. Si borras los datos del navegador se pierden. Descarga el JSON de vez en cuando.
</details>

<details><summary><b>¿Cómo paso mis mediciones a otro dispositivo?</b></summary>
Descarga el JSON en uno y usa <b>Importar JSON</b> en el otro. Las que ya estaban no se duplican.
</details>

<details><summary><b>¿Para qué son los botones Copiar?</b></summary>
Para cuando no se puede descargar, por ejemplo dentro de Claude o en un enlace compartido de Claude. Copias el texto y lo pegas donde quieras.
</details>

<details><summary><b>¿Sirve para filamento seda, metálico o translúcido?</b></summary>
Da un valor, pero poco confiable: esos acabados cambian de color con el ángulo de la luz o dejan ver lo de atrás. Funciona mejor con PLA y PETG mate o satinado de color sólido.
</details>

<details><summary><b>¿Tengo que imprimir la pieza patrón?</b></summary>
No. Puedes medir el filamento directo del carrete o una pieza impresa. La pieza solo ayuda a que todas las fotos salgan igual de ordenadas.
</details>

<details><summary><b>El CSV se ve raro en Excel</b></summary>
Si todo queda en una sola columna, tu Excel usa punto y coma. Usa <b>Datos → Desde texto/CSV</b> y elige coma como separador. El <a href="MANUAL.md">Manual</a> lo explica paso a paso.
</details>

## Estructura del repo
```
filament-color-measure/
├── app/                    la app (abrir index.html)
│   ├── index.html          página
│   ├── styles.css          estilos (tema claro y oscuro)
│   ├── color.js            matemática de color y exportación (también la usan las pruebas)
│   └── app.js              interfaz: foto, zonas, tarjetas, guardar
├── pieza/
│   ├── patron.py           fuente CAD paramétrica (CadQuery)
│   ├── README.md           cómo imprimir y usar la pieza
│   └── salida/             STL, STEP y PNG generados
├── dist/                   la app en un solo archivo HTML (generada)
├── tools/
│   ├── fcs.py              línea de comandos: mide, compara, valida, convierte, resumen, pieza, prueba
│   ├── empaqueta.py        arma dist/ desde app/
│   ├── foto_ejemplo.py     genera la foto de ejemplo
│   └── mapa.py             MAPA.md y búsquedas cortas (def, usa)
├── tests/                  pruebas de color (node) y cruzadas app ↔ CLI
├── ejemplos/               foto de ejemplo y sus mediciones (JSON y CSV)
├── docs/
│   ├── assets/banner.svg   banner
│   ├── capturas/           capturas de pantalla
│   ├── GITHUB_PAGES.md     publicar gratis
│   └── PROMPT.md           prompt del proyecto
├── index.html              manda a app/ (para GitHub Pages)
├── requirements.txt        Pillow para la CLI (CadQuery opcional)
├── .github/workflows/ci.yml  pruebas en cada push
├── MANUAL.md               manual para principiantes
├── CONTRIBUTING.md         cómo contribuir
├── AGENTS.md               instrucciones cortas para cualquier IA
├── llms.txt                índice del repo para IAs
├── MAPA.md                 mapa del repo (generado)
├── CLAUDE.md               reglas para Claude en este repo
└── LICENSE                 MIT
```

## Contribuir
Reportes de errores, fotos de prueba y mejoras son bienvenidos. Lee [CONTRIBUTING.md](CONTRIBUTING.md): Issues con foto de ejemplo y navegador, PRs pequeños, sin dependencias, en español.

**Para Claude y otras IAs:** empieza por [AGENTS.md](AGENTS.md) (una página con comandos y reglas) y [MAPA.md](MAPA.md); así no hace falta leer todo el repo. [llms.txt](llms.txt) es el índice corto.

## Licencia
[MIT](LICENSE) © 2026 Carlos Emiliano Escamilla Garibay (SPICESHY). Úsalo, cópialo y modifícalo libremente; solo conserva el aviso de licencia.
