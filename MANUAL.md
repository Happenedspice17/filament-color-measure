# Manual de Filament Color Scanner

Guía paso a paso para quien **nunca ha usado GitHub**. No necesitas programar, instalar nada ni crear cuenta.

## Índice
1. [Qué necesitas](#1-qué-necesitas)
2. [Descargar la app](#2-descargar-la-app)
3. [Descomprimir el ZIP](#3-descomprimir-el-zip)
4. [Abrir la app](#4-abrir-la-app)
5. [Tomar una buena foto](#5-tomar-una-buena-foto)
6. [Medir un color](#6-medir-un-color)
7. [Qué hacer con los avisos](#7-qué-hacer-con-los-avisos)
8. [Guardar tus mediciones](#8-guardar-tus-mediciones)
9. [Descargar y compartir los archivos](#9-descargar-y-compartir-los-archivos)
10. [Abrir el CSV en Excel o Google Sheets](#10-abrir-el-csv-en-excel-o-google-sheets)
11. [Imprimir la pieza patrón](#11-imprimir-la-pieza-patrón)
12. [Glosario](#12-glosario)

---

## 1. Qué necesitas
- Una computadora o un teléfono con un navegador actualizado (Chrome, Edge, Firefox o Safari).
- El filamento que quieres medir: el carrete, un pedazo impreso o una muestra de la [pieza patrón](pieza/README.md).
- **Una hoja blanca de impresora** (o una tarjeta gris 18 % si tienes). Sirve de referencia para corregir el color de la luz.

## 2. Descargar la app
1. Entra a la página del proyecto: **https://github.com/Happenedspice17/filament-color-measure**
2. Busca el botón verde **Code** (arriba de la lista de archivos).
3. En el menú que se abre, toca **Download ZIP**.
4. Se descarga un archivo llamado `filament-color-measure-main.zip` (normalmente en tu carpeta **Descargas**).

> **Atajo de un solo archivo:** en la página del proyecto entra a la carpeta **`dist`**, toca `filament-color-scanner.html` y luego el botón de descarga (**Download raw file**). Ese archivo es la app completa: ábrelo con el navegador y listo, sin descomprimir nada. Funciona también en el teléfono si lo abres con Chrome o Safari.

> **Atajo para el teléfono:** si el dueño del proyecto activó GitHub Pages, puedes usar la app directo en **https://happenedspice17.github.io/filament-color-measure/app/** sin descargar nada. Es la forma más fácil en el teléfono.

## 3. Descomprimir el ZIP
Un ZIP es una carpeta "empacada". Hay que sacarla antes de usarla.

**Windows**
1. Abre **Descargas** en el Explorador de archivos.
2. Clic derecho sobre `filament-color-measure-main.zip` → **Extraer todo…** → **Extraer**.
3. Se crea la carpeta `filament-color-measure-main`.

**Mac**
1. Abre **Descargas** en el Finder.
2. Doble clic sobre el ZIP. Aparece la carpeta `filament-color-measure-main` al lado.

**Android**
1. Abre la app **Files** (Archivos de Google) → **Descargas**.
2. Toca el ZIP → **Extraer**.

**iPhone / iPad**
1. Abre la app **Archivos** → **Descargas**.
2. Toca el ZIP una vez: se crea la carpeta.

> En el teléfono, abrir `index.html` desde un administrador de archivos **a veces no funciona**: el iPhone solo muestra una vista previa sin botones, y algunos Android no dejan que el navegador cargue los archivos de al lado. Si te pasa, usa el enlace web del atajo de arriba.

## 4. Abrir la app
1. Entra a la carpeta que descomprimiste y luego a la carpeta **`app`**.
2. Haz **doble clic en `index.html`**. Se abre en tu navegador.
3. Si se abre en otro programa (por ejemplo un editor de texto): clic derecho → **Abrir con** → elige Chrome, Edge, Firefox o Safari.

Importante:
- **No muevas `index.html` solo.** Necesita junto a él los archivos `styles.css`, `color.js` y `app.js`. Si quieres llevar la app a otro lado, copia la carpeta `app` completa, o usa `dist/filament-color-scanner.html`, que trae todo en un archivo.
- Funciona **sin internet**.
- Puedes agregar la página a tus favoritos para abrirla rápido.

## 5. Tomar una buena foto
La foto decide qué tan bueno sale el color. Sigue esto:

| Haz | Evita |
|---|---|
| **Luz de día indirecta**: junto a una ventana, sin que el sol pegue directo | Sol directo, focos amarillos, luces de colores |
| **Sin flash** | Flash: hace reflejos y cambia el color |
| **Sin sombras** sobre el filamento ni sobre la hoja | Taparte la luz con el teléfono o la mano |
| **Hoja blanca al lado** del filamento, en la misma foto y con la misma luz | Hoja en otra foto, en sombra o arrugada |
| **Foto desde arriba**, de frente, con el teléfono paralelo a la mesa | Foto de lado: aparecen brillos |
| Superficie **plana y mate** del filamento | Bordes, curvas con brillo, partes transparentes |
| Modo normal de la cámara | Filtros, modo retrato, "embellecer" |

Consejos:
- Acércate lo suficiente para que el filamento ocupe buena parte de la foto, pero sin que la cámara se desenfoque.
- Si usas la [pieza patrón](pieza/README.md), pon las muestras en los huecos y un pedazo de hoja blanca en la ventana **REF**. Así cada foto sale igual.
- Toma todas las fotos con la **misma luz** si vas a comparar colores entre sí.

## 6. Medir un color
1. Toca **Tomar foto** (en el teléfono abre la cámara) o **Subir foto** (eliges una foto que ya tienes). En la computadora también puedes **arrastrar** una foto sobre el recuadro.
2. Verás tu foto. Arriba está seleccionado **1 · Filamento**.
3. **Arrastra el dedo o el mouse** sobre una parte plana del filamento. Aparece un rectángulo naranja que dice *Filamento*. Si solo tocas, se marca un cuadro pequeño.
4. A la derecha ya aparece el color con su **HEX**, **RGB** y **CIELAB**.
5. Toca **2 · Referencia blanca** y arrastra sobre la hoja blanca. Aparece un rectángulo azul punteado que dice *Referencia*. Debajo dirá *"Referencia marcada: la luz se corrige con ella."*
6. En **Referencia**, elige lo que usaste: *Hoja blanca de impresora*, *Tarjeta gris 18 %* o *Pieza en PLA blanco*.
7. Si quieres corregir una zona, vuelve a elegir el modo (1 o 2): arrastra **dentro** del rectángulo para moverlo, o arrastra **fuera** de él para dibujar uno nuevo.

## 7. Qué hacer con los avisos
Debajo del color pueden salir avisos. No impiden guardar, pero te dicen si conviene repetir la foto.

| Aviso | Qué hacer |
|---|---|
| Zona pequeña | Arrastra un rectángulo más grande. |
| Hay reflejos o zonas quemadas | Cambia el ángulo, aléjate de la luz directa, quita el flash. |
| El color no es parejo en la zona | Marca una parte plana, sin sombra ni brillo. |
| Sin referencia blanca | Marca la hoja blanca (paso 5 de arriba). |
| La referencia está quemada o vacía | La foto está muy iluminada: baja la luz o marca otra parte de la hoja. |
| La referencia tiene píxeles quemados | Igual que arriba: la foto está sobreexpuesta. |
| La referencia no está pareja | Marca una parte de la hoja sin sombra. |
| La referencia salió con mucho tinte | La luz es muy amarilla o muy azul. Se corrigió, pero con luz de día sale mejor. |
| La referencia se ve oscura para ser blanca | Revisa que elegiste bien el tipo de referencia. |
| La muestra salió más clara que la referencia | La referencia debe ser lo más claro de la foto. Revisa que marcaste la hoja. |
| La foto tiene poca resolución | Usa una foto más grande (más de 600 px por lado). |

## 8. Guardar tus mediciones
1. Escribe un nombre en **Nombre (opcional)**, por ejemplo *PLA rojo eSUN*. Si no escribes nada, se llama *Color 1*, *Color 2*, etc.
2. Toca **Guardar medición**. Aparece una tarjeta en **Mis mediciones**.
3. En la tarjeta puedes **cambiar el nombre** tocándolo, y ver si se midió *con referencia* o *sin referencia* y si tuvo avisos.
4. **Eliminar** borra una tarjeta. Si te equivocaste, toca **Deshacer** en el mensaje que sale abajo.
5. **Vaciar** borra todas. Pide tocar otra vez para confirmar, y también deja **Deshacer**.

> Las tarjetas se guardan **solo en ese navegador de ese dispositivo**. Si borras el historial o los datos del navegador, o usas modo incógnito, se pierden. **Descárgalas** para tener una copia.

## 9. Descargar y compartir los archivos
En **Mis mediciones** hay estos botones:

- **Descargar JSON**: archivo completo (incluye la corrección de luz y los avisos). Sirve para volver a cargarlo después.
- **Descargar CSV**: tabla para Excel o Google Sheets.
- **Copiar JSON** / **Copiar CSV**: copian el texto; pégalo en Notas, un correo o WhatsApp.
- **Importar JSON**: carga un JSON que descargaste antes, por ejemplo en otro teléfono o computadora. No repite las mediciones que ya tienes.

Los archivos se llaman `colores-filamento-AAAA-MM-DD.json` o `.csv` (con la fecha del día) y quedan en tu carpeta **Descargas**. Para compartirlos, adjúntalos como cualquier archivo en WhatsApp, correo o Drive.

> **Si usas la app dentro de Claude** (Claude Artifact): para descargar, Claude le pide permiso al dueño; y si abriste un enlace compartido, no se puede descargar. En esos casos sale una ventana con el texto para copiar, o usa directamente **Copiar JSON / Copiar CSV**.

## 10. Abrir el CSV en Excel o Google Sheets
El CSV tiene estas columnas: **Nombre, HEX, R, G, B, L, a, b, Fecha**.

**Excel (Windows o Mac)**
1. Doble clic en el archivo `.csv`. Normalmente se abre con cada dato en su columna.
2. Si todo sale en una sola columna (pasa cuando tu Excel usa punto y coma), abre un libro vacío → pestaña **Datos** → **Desde texto/CSV** → elige el archivo → en **Delimitador** elige **Coma** → **Cargar**.
3. Si los decimales salen raros (por ejemplo 43.8 convertido en fecha), en ese mismo asistente cambia el tipo de las columnas L, a y b a número, o cambia la configuración regional a usar punto decimal.

**Google Sheets**
1. Entra a **sheets.google.com** → hoja en blanco.
2. **Archivo** → **Importar** → **Subir** → elige el CSV.
3. En **Tipo de separador** deja **Detectar automáticamente** o elige **Coma** → **Importar datos**.

**Sin descargar:** toca **Copiar CSV** y pega directo en la celda A1 de Google Sheets o Excel. Si todo queda en una columna, usa **Datos → Dividir texto en columnas** con coma como separador.

## 11. Imprimir la pieza patrón
La pieza es opcional. Ayuda a que todas tus fotos salgan igual.

1. Descarga los archivos de la carpeta `pieza/salida/`:
   - `tablero_patron.stl` (el tablero)
   - `muestra_20mm.stl` (una muestra; imprime una por cada filamento)
2. Ábrelos en tu programa de laminado (Cura, PrusaSlicer, Bambu Studio, OrcaSlicer…).
3. Imprime **planos, tal como vienen, sin soportes**.
4. **Tablero**: PLA gris o negro mate, capa 0.2 mm, 3 paredes, 15 % de relleno.
5. **Muestras**: capa 0.2 mm, 100 % de relleno (o 4 paredes), **sin planchado (ironing)**, y la misma configuración para todas. Se mide la **cara de arriba**.
6. Pon las muestras en los huecos numerados (1 a 8) y un pedazo de hoja blanca en la ventana **REF**. Para sacar una muestra, empújala desde abajo por el hoyo del centro.
7. El hoyo de 4 mm de cada muestra sirve para colgarla del carrete con un hilo o un aro.

Más detalles en [pieza/README.md](pieza/README.md).

## 12. Glosario

| Término | Qué es |
|---|---|
| **Filamento** | El hilo de plástico (PLA, PETG, etc.) que usa una impresora 3D. Viene enrollado en un carrete. |
| **HEX** | Código de color de 6 letras y números, como `#C8242B`. Es el que usan las páginas web y programas de diseño. |
| **RGB** | El color dicho como cantidad de **R**ojo, **V**erde (Green) y **A**zul (Blue), cada uno de 0 a 255. |
| **CIELAB (Lab)** | Forma de describir el color parecida a como lo ve el ojo: **L** = claridad (0 negro, 100 blanco), **a** = de verde (−) a rojo (+), **b** = de azul (−) a amarillo (+). Sirve para comparar colores. |
| **Balance de blancos** | Corregir el tono de la luz (amarillenta, azulada) usando algo que sabemos que es blanco o gris, como la hoja. |
| **Referencia** | Lo que marcas como blanco o gris conocido para hacer el balance de blancos. |
| **STL** | Archivo 3D con la forma de una pieza, para mandarla a imprimir. |
| **STEP** | Archivo 3D "de ingeniería" que se puede abrir y modificar en programas CAD como Fusion 360, FreeCAD u Onshape. |
| **JSON** | Archivo de texto con datos ordenados. La app lo usa para guardar e importar tus mediciones completas. |
| **CSV** | Tabla en texto, con datos separados por comas. Se abre en Excel o Google Sheets. |
| **Laminador (slicer)** | Programa que convierte el STL en instrucciones para la impresora. |
| **Planchado (ironing)** | Opción del laminador que alisa la última capa. Da brillo, por eso no se usa en las muestras. |
