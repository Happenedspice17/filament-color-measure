# CLAUDE.md · Filament Color Scanner

Herramienta open source (MIT) para medir el color de filamentos 3D con una foto. Repo **público**: https://github.com/Happenedspice17/filament-color-measure. Dueño: Charles (SPICESHY). Todo en español de México, sencillo.

## Primero
Lee `AGENTS.md` (comandos y reglas en una página) y `MAPA.md`. No repitas aquí lo que ya dice AGENTS.md.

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

## PRs
Rama → PR → **merge tú** (Charles no revisa GitHub). Un PR por cambio, con pruebas pasando y descripción de qué cambió y cómo se probó.
