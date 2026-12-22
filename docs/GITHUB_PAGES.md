# Publicar gratis en GitHub Pages

GitHub Pages convierte el repo en una página web gratis. Así cualquiera abre la app desde el teléfono con un enlace, sin descargar nada.

> **No se activa sola.** Hay que hacerlo una vez desde **Settings**, con una cuenta que tenga permisos de administrador en el repo. Activarla o no lo decide el dueño del proyecto.

## Requisitos
- El repo debe ser **público** (en cuentas gratis, Pages solo funciona con repos públicos).
- Los archivos de la app en la rama `main`, carpeta `app/`.

## Opción A: desde la rama (la más sencilla)
1. Entra al repo en GitHub: **https://github.com/Happenedspice17/filament-color-measure**
2. Arriba, pestaña **Settings** (Configuración).
3. En el menú de la izquierda, **Pages**.
4. En **Build and deployment** → **Source**, elige **Deploy from a branch**.
5. En **Branch**, elige **`main`** y la carpeta **`/ (root)`**. Toca **Save**.
6. Espera uno o dos minutos. Arriba de esa misma página aparece *"Your site is live at…"*.
7. Abre la app en:

   **https://happenedspice17.github.io/filament-color-measure/**

   El `index.html` de la raíz redirige a **`/app/`**, donde está la app. También puedes abrir `…/filament-color-measure/app/` directo.

Cada vez que se actualice `main`, la página se actualiza sola en uno o dos minutos.

## Opción B: publicar solo la carpeta `app/`
La opción A ya abre la app desde la dirección corta (redirige a `/app/`). Si además quieres que la app viva en la raíz sin redirección, hay dos caminos:

- **GitHub Action:** en **Settings → Pages → Source** elige **GitHub Actions** y agrega un flujo que suba solo la carpeta `app/` (con las acciones oficiales `actions/upload-pages-artifact` y `actions/deploy-pages`, `path: app`). El repo todavía no trae ese archivo.
- **Mover la app:** pasar los archivos de `app/` a una rama o carpeta que Pages sirva como raíz (por ejemplo `docs/`, eligiendo esa carpeta en el paso 5). Si se hace, hay que actualizar los enlaces del README, el manual y las pruebas.

La opción A no requiere cambiar nada del repo; por eso es la recomendada.

## Comprobar que funciona
1. Abre el enlace en el teléfono.
2. Toca **Tomar foto**: debe abrir la cámara.
3. Mide un color y guárdalo. Cierra y vuelve a abrir el enlace: la tarjeta debe seguir ahí (se guarda en ese navegador).
4. Toca **Descargar CSV** y revisa que el archivo llegue a Descargas.

## Problemas comunes

| Problema | Solución |
|---|---|
| Sale *404 There isn't a GitHub Pages site here* | Espera unos minutos más, revisa que elegiste `main` y `/ (root)`, y abre la dirección corta o la que termina en `/app/`. |
| No aparece la opción Pages | El repo es privado o tu cuenta no tiene permisos de administrador. |
| La página se ve sin estilos | Revisa que `styles.css`, `color.js` y `app.js` estén en `app/` junto a `index.html`. |
| Veo una versión vieja | Recarga sin caché (Ctrl + Shift + R) o espera a que termine la publicación en la pestaña **Actions**. |

Para quitarla: **Settings → Pages → Unpublish site** (o en **Branch** elige *None*).
