# Cambios / Changelog

## 0.3.0 · 2026-12-25

**Seguridad.** pypdf pasa de 7.4.0 a 7.4.2. Con la versión anterior, un PDF preparado a propósito podía agotar la memoria del equipo con solo abrirlo (avisos GHSA-rvrg-hgq3-7xhv y GHSA-rv89-cpj4-746j, [notas de pypdf](https://github.com/py-pdf/pypdf/releases/tag/7.4.2)). No expone el contenido de tus documentos. Si exportaste una habilidad antes de esta versión, cambia `pypdf==7.4.0` por `pypdf==7.4.2` en su `scripts/requirements.txt` y vuelve a instalar, o expórtala de nuevo.

- Las dependencias del programa portátil se fijan en un solo archivo. Antes había cuatro copias y una de ellas detuvo esta actualización.
- Se incluye la habilidad Trazo Duplex con su prueba integrada.
- El editor web permite **Revisar pares** antes de guardar y avisa si el ejemplo queda en un orden incorrecto.
- Hay un formulario voluntario para contar una experiencia de uso y un canal privado para avisar de vulnerabilidades.

**Security.** pypdf moves from 7.4.0 to 7.4.2. With the earlier version, opening a crafted PDF could exhaust the computer's memory. It does not expose document contents. If you exported a skill before this release, change `pypdf==7.4.0` to `pypdf==7.4.2` in its `scripts/requirements.txt` and reinstall, or export it again.

- The portable runner's dependencies are pinned in one file. There used to be four copies, and one of them held back this update.
- The Trazo Duplex skill ships with its built-in test.
- The web editor adds **Check pairs** before saving and warns when the sample ends up in the wrong order.
- There is an optional usage form and a private channel for vulnerability reports.

## 0.2.0 · 2026-12-15

Plantillas para repetir una edición PDF con otros archivos, borradores de pasos y comprobación de las habilidades exportadas desde el navegador.

Reusable layouts for replaying a PDF edit on other files, step drafts and checks of the skills exported from the browser.

## 0.1.0 · 2026-12-15

Primera versión. Grabador de ventana, editor de escaneos, habilidades exportables y utilidades de mantenimiento.

First version. Window recorder, scan editor, exportable skills and maintenance tools.
