# CLAUDE.md · Filament Color Scanner

Herramienta open source (MIT) para medir el color de filamentos 3D con una foto. Repo **público**: https://github.com/Happenedspice17/filament-color-measure. Dueño: Charles (SPICESHY). Todo en español de México, sencillo.

## Primero
Lee `AGENTS.md` (comandos y reglas en una página) y `MAPA.md` antes de explorar. No repitas aquí lo que ya dice AGENTS.md.

## Reglas de la app
- La app es la carpeta `app/` **sin dependencias**: HTML, CSS y JS vanilla, sin npm, CDN ni librerías.
- Debe seguir funcionando en los tres lugares: **`file://`** (doble clic, sin internet), **GitHub Pages** y **Claude Artifact**. Por eso:
  - scripts clásicos con `<script src>`, **sin módulos ES** (`type="module"` no carga en `file://`);
  - **sin `fetch`** ni recursos externos;
  - **sin `alert`, `confirm` ni `prompt`** (están bloqueados en Artifact): usar el toast y la confirmación de dos toques;
  - toda descarga con **fallback de copiar** (en Artifact la descarga pide permiso al dueño y no existe en enlaces compartidos);
  - `localStorage` puede fallar: siempre dentro de `try`.
- La matemática de color vive en `app/color.js` y se replica en `tools/fcs.py`. Si cambias el método, cambia los dos y las pruebas, y verifica que den lo mismo.
- Nada sale del dispositivo: sin telemetría, sin servidores, sin cuentas.
- Textos de la app y documentación en español de México, sencillo.
- Los colores son **estimaciones**; no prometas exactitud de espectrofotómetro en textos ni en código.

## Documentación
- `README.md` profesional (banner, badges, índice, secciones claras); si cambia algo visible, actualiza README y `MANUAL.md`.
- Cada carpeta importante lleva `README.md` con una primera línea que diga qué hay (es la que sale en el mapa).

## Repo
- `dist/filament-color-scanner.html` se genera con `python3 tools/empaqueta.py`; el CI falla si no está al día.

## Trabajo completo
Charles no revisa GitHub: lo que entregues es lo que queda. Por eso:
- **Termina, no te detengas en el primer paso.** Una tarea acaba cuando el resultado existe y lo verificaste: corre el script, la prueba, el render o el export, lee la salida y arregla lo que falle antes de reportar.
- **Si algo falla, busca otra vía** (otro comando, otro script, otra fuente) antes de decir que no se puede. Di qué probaste.
- **Decide tú lo reversible** (nombres, carpetas, formato, el valor por defecto razonable) y di en una línea qué elegiste. Pregunta solo lo que cuesta dinero, se publica o no se puede deshacer.
- **PRs:** rama → commit → PR → espera los checks → si están verdes, haz merge tú (squash) y borra la rama. Si un check falla, arréglalo en la misma rama; no lo desactives.
- **Deja el repo mejor que como lo encontraste:** si falta una ruta, un script o una regla, o una está mal, arréglala en el mismo PR (tabla de `AGENTS.md`, `tools/README.md`, `MAPA.md`).
- **Cierra con el siguiente paso:** al reportar, di qué sigue; si es reversible y está dentro del repo, hazlo.
- **Artifacts solo si hacen falta:** Charles decide qué se vuelve artifact. Si no lo pidió, entrega en lo que gaste menos tokens y se lea muy fácil para alguien visual (texto corto, o un PDF en LaTeX con buen estilo). Cuando sí haya artifact, página, widget o visor, que se vea pulido: iPhone primero, luego compu.
- Un PR por cambio, con descripción de qué cambió y cómo se probó.

## Verificar antes del PR
`node tests/color.test.js` · `python3 tools/fcs.py prueba` · `python3 tests/cruzado.py` · `python3 tools/empaqueta.py --revisa` (lo mismo que corre el CI) · `python3 tools/mapa.py` si moviste archivos.
