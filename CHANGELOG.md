# Cambios / Changelog

## 0.3.0 · 2026-12-25

**Seguridad.** Se actualizan los dos componentes que abren los PDF. Los fallos anteriores podían activarse con un archivo preparado a propósito. Hasta actualizar, abre solo PDF de confianza.

- pypdfium2 pasa de 5.15.2 a 5.16.0. Su motor PDFium corrige CVE-2026-153142, un desbordamiento de búfer que [Chrome](https://chromereleases.googleblog.com/2026/12/stable-channel-update-for-desktop_0515809033.html) califica de gravedad alta.
- pypdf pasa de 7.4.0 a 7.4.2. Abrir un archivo podía consumir gigabytes de memoria. [Su proyecto](https://github.com/py-pdf/pypdf/security/advisories) lo explica en los avisos GHSA-rvrg-hgq3-7xhv y GHSA-rv89-cpj4-746j.

Si exportaste una habilidad antes de esta versión, expórtala de nuevo. También puedes poner `pypdf==7.4.2` y `pypdfium2==5.16.0` en su `scripts/requirements.txt` y volver a instalar.

**Otros cambios**

- Las dependencias del programa portátil se fijan en un solo archivo. Antes había cuatro copias y una de ellas detuvo esta actualización.
- Se incluye la habilidad Trazo Duplex con su prueba integrada. Se instala con `npx skills add` o desde el catálogo de Codex, que pasa a la versión 0.1.1.
- El editor web permite **Revisar pares** antes de guardar y avisa si el ejemplo queda en un orden incorrecto.
- En Windows, la aplicación local podía perder su respuesta al rechazar una solicitud. Ahora lee hasta 2 MiB pendientes antes de cerrar.
- Hay un formulario voluntario para contar una experiencia de uso, un canal privado para avisar de vulnerabilidades y una [página de privacidad](https://d4nniel.github.io/trazo/privacy/).

**Security.** The two components that open PDFs are updated. A crafted file could trigger the earlier flaws. Until you update, open only PDFs you trust.

- pypdfium2 moves from 5.15.2 to 5.16.0. Its PDFium engine fixes CVE-2026-153142, a buffer overflow that [Chrome](https://chromereleases.googleblog.com/2026/12/stable-channel-update-for-desktop_0515809033.html) rates as high severity.
- pypdf moves from 7.4.0 to 7.4.2. Opening a file could use gigabytes of memory. [Its project](https://github.com/py-pdf/pypdf/security/advisories) explains this in advisories GHSA-rvrg-hgq3-7xhv and GHSA-rv89-cpj4-746j.

If you exported a skill before this release, export it again. You can also set `pypdf==7.4.2` and `pypdfium2==5.16.0` in its `scripts/requirements.txt` and reinstall.

**Other changes**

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
