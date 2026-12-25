# Cambios / Changelog

## 0.3.0 · 2026-12-25

**Seguridad.** pypdf pasa de 7.4.0 a 7.4.2. Con la versión anterior, un PDF preparado a propósito podía consumir gigabytes de memoria con solo abrirlo (avisos GHSA-rvrg-hgq3-7xhv y GHSA-rv89-cpj4-746j, [notas de pypdf](https://github.com/py-pdf/pypdf/releases/tag/7.4.2)). No expone el contenido de tus documentos. Si exportaste una habilidad antes de esta versión, cambia `pypdf==7.4.0` por `pypdf==7.4.2` en su `scripts/requirements.txt` y vuelve a instalar, o expórtala de nuevo.

- Las dependencias del programa portátil se fijan en un solo archivo. Antes había cuatro copias y una de ellas detuvo esta actualización.
- Se incluye la habilidad Trazo Duplex con su prueba integrada. Se instala con `npx skills add` o desde el catálogo de Codex, que pasa a la versión 0.1.1.
- El editor web permite **Revisar pares** antes de guardar y avisa si el ejemplo queda en un orden incorrecto.
- En Windows, la aplicación local podía perder su respuesta al rechazar una solicitud. Ahora lee hasta 2 MiB pendientes antes de cerrar.
- Hay un formulario voluntario para contar una experiencia de uso, un canal privado para avisar de vulnerabilidades y una [página de privacidad](https://d4nniel.github.io/trazo/privacy/).

**Security.** pypdf moves from 7.4.0 to 7.4.2. With the earlier version, just opening a crafted PDF could use gigabytes of memory. It does not expose document contents. If you exported a skill before this release, change `pypdf==7.4.0` to `pypdf==7.4.2` in its `scripts/requirements.txt` and reinstall, or export it again.

- The portable runner's dependencies are pinned in one file. There used to be four copies, and one of them held back this update.
- The Trazo Duplex skill ships with its built-in test. Install it with `npx skills add` or from the Codex catalog, now at version 0.1.1.
- The web editor adds **Check pairs** before saving and warns when the sample ends up in the wrong order.
- On Windows, the local app could lose its answer when it rejected a request. It now reads up to 2 MiB of pending data before closing.
- There is an optional usage form, a private channel for vulnerability reports and a [privacy page](https://d4nniel.github.io/trazo/privacy/).

## 0.2.0 · 2026-12-15

Plantillas para repetir una edición PDF con otros archivos, borradores de pasos y comprobación de las habilidades exportadas desde el navegador.

Reusable layouts for replaying a PDF edit on other files, step drafts and checks of the skills exported from the browser.

## 0.1.0 · 2026-12-15

Primera versión. Grabador de ventana, editor de escaneos, habilidades exportables y utilidades de mantenimiento.

First version. Window recorder, scan editor, exportable skills and maintenance tools.
