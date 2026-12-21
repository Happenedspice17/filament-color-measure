# Cómo contribuir

Gracias por ayudar a mejorar **Filament Color Scanner**. Cualquier aporte cuenta: un reporte de error, una foto de prueba, una corrección de texto o código.

## Reportar un error
Abre un **Issue** en https://github.com/Happenedspice17/filament-color-measure/issues e incluye:

1. **Qué pasó** y qué esperabas que pasara.
2. **Pasos** para repetirlo (qué botón, qué modo, qué referencia elegiste).
3. **Navegador y dispositivo**: por ejemplo *Chrome 131 en Android 14* o *Safari en iPhone 15, iOS 18*.
4. **Cómo abriste la app**: doble clic en `app/index.html`, GitHub Pages o Claude Artifact.
5. **Una foto de ejemplo** con la que pase, si se puede. Si el problema es el color, di qué color esperabas (por ejemplo el HEX que da el fabricante).
6. El **texto del aviso** que salió, si salió alguno.

> No subas fotos con datos personales (caras, documentos, direcciones).

## Proponer una mejora
Abre un Issue con la etiqueta *mejora* y explica **para qué** serviría y **a quién** le ayuda. Si es un cambio grande, platícalo en el Issue antes de programarlo.

## Correr las pruebas
No hay que instalar dependencias: solo Node y Python 3.

```bash
node tests/color.test.js       # matemática de color de la app (JavaScript)
python3 tools/fcs.py prueba    # misma prueba en Python y, si hay Node, también la de JavaScript
```

Las dos deben terminar con *Todas las pruebas pasaron* / *Todo bien*. Además, abre `app/index.html` con doble clic y prueba a mano: subir una foto, marcar filamento y referencia, guardar, descargar y copiar.

Si cambias la pieza, rehaz los archivos con `python3 tools/fcs.py pieza` (necesita `python3 -m pip install cadquery trimesh matplotlib`) y sube los STL, STEP y PNG nuevos.

## Estilo
- **Sin dependencias**: JavaScript, HTML y CSS "a mano" (vanilla). Nada de npm, frameworks ni librerías por CDN.
- La app debe seguir funcionando al abrirla con **doble clic** (`file://`), en **GitHub Pages** y como **Claude Artifact**. Por eso: scripts normales (no módulos ES), sin `fetch`, sin `alert`/`confirm`/`prompt`, y toda descarga con su alternativa de **Copiar**.
- La matemática de color va en `app/color.js` (también la usan las pruebas en Node); la interfaz va en `app/app.js`. Si cambias el método de color, cambia también `tools/fcs.py` para que den lo mismo.
- **Todo en español** de México, sencillo: textos de la app, comentarios, nombres de funciones y documentación.
- Nada sale del dispositivo: sin analíticas, sin servidores, sin cuentas.

## Pull requests
1. Haz un fork o una rama con un nombre claro (`arregla-importar-csv`, `mejora-aviso-reflejos`).
2. **Un PR = un cambio.** PRs pequeños se revisan y se aceptan más rápido.
3. Corre las pruebas antes de mandarlo.
4. En la descripción explica qué cambia, por qué y cómo lo probaste (navegador y dispositivo).
5. Si cambia algo que ve el usuario, agrega una captura y actualiza el `README.md` o el `MANUAL.md`.

Al contribuir aceptas que tu aporte se publique bajo la [licencia MIT](LICENSE) del proyecto.
