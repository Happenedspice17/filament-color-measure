# Prompt del proyecto

Versión limpia del encargo original de Charles (21-dic-2026): mismas ideas, sin repeticiones y sin lo que se quitó (ver [Qué se quitó y por qué](#qué-se-quitó-y-por-qué)).

---

## Objetivo
Crear **Filament Color Scanner**, una herramienta open source (licencia MIT) para medir el color de filamentos de impresión 3D con una foto. Público: makers y principiantes de habla hispana. Todo en español de México, sencillo.

## App web
- Un solo proyecto en HTML, CSS y JavaScript **sin dependencias** ni instalación. La misma app debe funcionar:
  - abriendo `index.html` con doble clic, sin internet;
  - publicada en GitHub Pages;
  - como Claude Artifact.
- Entrada de imagen: **Tomar foto** (abre la cámara del teléfono) y **Subir foto**.
- La persona marca arrastrando sobre la foto:
  1. la **zona del filamento**;
  2. una **referencia**: hoja blanca, tarjeta gris 18 % o pieza en PLA blanco.
- Funciona bien en teléfono y en computadora (táctil y mouse).

## Cálculo del color
- Color robusto de la zona: descartar píxeles quemados y negros, recortar el 10 % más claro y el 10 % más oscuro, y tomar la mediana por canal en RGB lineal.
- Balance de blancos con la referencia (von Kries).
- Mostrar **HEX**, **RGB** y **CIELAB** (siempre, como estimación suponiendo sRGB y blanco D65).
- Avisos claros cuando el resultado no es confiable: reflejos, zona no pareja o muy pequeña, sin referencia, referencia quemada o teñida, poca resolución.

## Guardar y exportar
- Cada medición se guarda como **tarjeta de color** con nombre editable, fecha y si usó referencia; se puede eliminar (con deshacer).
- La colección se guarda en el navegador y se puede vaciar con confirmación.
- Exportar a **JSON** (colección completa, reimportable) y **CSV** (columnas `Nombre,HEX,R,G,B,L,a,b,Fecha`, que abra bien en Excel y Google Sheets).
- Importar un JSON exportado antes.
- Donde no se pueda descargar (por ejemplo en Claude), ofrecer **copiar** el JSON o CSV.

## Privacidad
Todo se procesa en el dispositivo. Sin cuenta, sin servidores, sin telemetría.

## Pieza patrón imprimible
- Tablero para acomodar varias muestras numeradas y una ventana para la referencia, más una muestra estándar imprimible.
- Entregar **STL** para imprimir, **STEP**, y un **script CAD paramétrico** como fuente.
- Indicar parámetros de impresión recomendados y dejar claro que la pieza no garantiza fidelidad de color.

## Documentación
- `README.md` profesional: banner, badges, qué es, cómo usarlo, capturas, exportación, pieza, límites de exactitud, privacidad, preguntas frecuentes y estructura.
- `MANUAL.md` para principiantes: descargar sin saber GitHub, tomar una buena foto, usar la app, exportar, abrir el CSV e imprimir la pieza; con glosario.
- `CONTRIBUTING.md`, `LICENSE` (MIT) e instrucciones para publicar en GitHub Pages.
- Explicar con honestidad los límites: es una estimación, no un espectrofotómetro.

## Pruebas y criterios de aceptación
- Pruebas automáticas de la matemática de color: conversiones conocidas, foto sintética con luz de color, reflejos y sombras (con referencia debe acercarse al color real), y exportación JSON/CSV (comas, comillas y fórmulas en nombres).
- La app abre por doble clic sin errores; subir foto, marcar zonas, guardar, exportar, copiar e importar funcionan.
- La pieza: malla cerrada, base plana y sin voladizos.

---

## Para IAs (eficiencia de tokens)
- Que otra persona pueda pasarle el repo a una IA con instrucciones y la IA no tenga que leerlo todo:
  - `AGENTS.md` de una página con comandos y reglas; `llms.txt` como índice; `MAPA.md` generado por script.
  - Una versión de **un solo archivo** (`dist/filament-color-scanner.html`) para pegar como Artifact o descargar.
  - Scripts con salida corta para medir, validar, convertir y comparar, en vez de ir paso por paso.

## Qué se quitó y por qué

| # | Del prompt original | Cambio | Por qué |
|---|---|---|---|
| 1 | Versión separada para Claude Artifact | Una sola app que funciona en ambos lados | Mantener dos copias hace que se separen; los botones Copiar cubren lo que Claude no deja descargar. |
| 2 | Cámara en vivo dentro de la página | **Tomar foto** abre la cámara del teléfono | Funciona en todos lados, incluso en Artifact, donde la cámara en vivo está bloqueada. |
| 3 | "CIELAB cuando sea posible" | Siempre se calcula | Siempre es posible, como estimación suponiendo sRGB D65. |
| 4 | Exportar toda la sesión en un solo archivo | Se quitó | Es lo mismo que el JSON de la colección. |
| 5 | "STEP o modelo paramétrico, si es viable" + "archivo fuente CAD" | Un script CadQuery (fuente y paramétrico) más STEP | Eran el mismo pedido dicho dos veces. |
| 6 | Comprobar que el manual sea comprensible para principiantes | Se quitó como criterio | No se puede probar sin personas reales. |
| 7 | Verificar que el STL sea imprimible | Se verifica malla cerrada, base plana y sin voladizos | La impresión real la hace Charles. |
| 8 | Probar captura desde cámara | Se prueba en el teléfono real | En la nube solo se pudo probar subir foto. |
| 9 | Publicar en GitHub Pages | Hay instrucciones ([GITHUB_PAGES.md](GITHUB_PAGES.md)) | Activarlo lo decide Charles. |
