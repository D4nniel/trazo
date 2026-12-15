<!-- check: intro -->
# Trazo

[Español](README.md) · [English](README.en.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md)

**Teach a task once. Repeat it on another set of scans.** Trazo lets you reorder a scanned document, review the steps and turn them into a portable skill. The workflow runs locally without a provider account or model requests.

**Español** · [Crear un SKILL.md](https://d4nniel.github.io/trazo/) · [Calcular el orden de un escaneo a doble cara](https://d4nniel.github.io/trazo/pdf/)

**Try Trazo in your browser** · [Skill builder](https://d4nniel.github.io/trazo/en/) · [Scan order calculator](https://d4nniel.github.io/trazo/en/pdf/)

Try the examples without installing anything or signing up. Your browser processes the fields locally. Use sample data and review the preview before downloading. Recording and PDF editing run in the local app.

[Download preview 0.2.0](https://github.com/D4nniel/trazo/releases/tag/v0.2.0) · [Automated checks](https://github.com/D4nniel/trazo/actions/workflows/ci.yml) · [Suggest a reproducible case](https://github.com/D4nniel/trazo/issues/new/choose)

**What can be replayed.** Turn page selections, rotations and ordering across one or two PDFs into a template. For other apps, record a window, mark important moments and export reviewed instructions. External steps require human action. The sample inputs are fictional.

<!-- check: setup -->
## Quick start

Use 64-bit Python 3.12. On Windows, open a terminal in the project directory and run

```sh
python -m venv .venv
.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.venv\Scripts\python.exe -m trazo studio
```

Installation downloads packages from PyPI. On subsequent launches you can use [Abrir Trazo.cmd](Abrir%20Trazo.cmd). For Linux or macOS, activate the virtual environment first.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python -m trazo studio
```

The server picks a port on 127.0.0.1. Close the tab and stop the server with Ctrl+C when finished. The following commands assume an active virtual environment.

<!-- check: demo -->
## Teach with four pages and replay with six

1. Open **Editor PDF**. The sample stacks are 1, 3 and 4, 2. Leave reverse order selected, press **Intercalar** and verify 1, 2, 3, 4.
2. Select **Guardar copia**. Trazo reopens the generated PDF in memory, then compares renderings, rotations and supported link destinations. Inspect the copy.
3. Edit the steps in **Secuencia**. Add keyboard equivalents where appropriate. Use the plus sign on a row to insert after it.
4. Choose **Crear habilidad**. Check the back stack order, replace names with parameters, review the preview and save the ZIP. Standalone SKILL.md files need the other ZIP contents whenever they reference those resources.
5. Extract into a new folder. Review the instructions, code and any template before installing a skill. Replay on a fresh batch. If a side is missing, stop and rescan.

For a browser-free demo run these commands in a clean directory. Use fresh output paths.

```sh
python -m trazo demo ejemplos
python -m trazo check ejemplos/intercalar-escaneos
python -m trazo replay ejemplos/6/anversos.pdf ejemplos/6/reversos.pdf copia.pdf
python -m trazo compare copia.pdf ejemplos/6/copia.pdf
```

This command should return exit code 2 and leave the output absent because one back is missing.

```sh
python -m trazo replay ejemplos/incompleto/anversos.pdf ejemplos/incompleto/reversos.pdf falta.pdf
```

<!-- check: templates -->
## Save an edit without sharing the source files

Try **Unir A y B**, **Girar en grupo** for stack B at 180° and **Elegir páginas** with `4-3, 1`. The resulting pages should read 2, 4 and 1, with the first two rotated. Open a thumbnail for a larger view. **Plantillas** saves positions as JSON. Confirm the one omitted page before applying the result.

```sh
python -m trazo replay ejemplos/4/anversos.pdf ejemplos/4/reversos.pdf seleccion.pdf --layout ejemplos/seleccion.json
```

Fixed selections require matching input page counts. Appending, interleaving and whole-stack rotations can adapt to new counts. For one input use slot A and leave out the second PDF in the command. Originals are preserved. A reduced visual check cannot guarantee that every document property survives.

<!-- check: capture -->
## Record a window

Prepare a window with mock data. Choose **Preparar captura**, select a window or tab and drag over fixed areas in the preview to cover them. Choose **Iniciar grabación**. Pause before sensitive actions. Stop, review and discard unneeded clips. Recordings stay in memory unless you explicitly download them.

Press **Marcar paso** to flag a moment the detector might miss. Describe each marker before approving it. **Borrador de pasos** saves text and keyboard instructions to JSON. Restoring adds manual notes pending review. Check text for sensitive data before saving. Fixed masks cannot follow scrolling elements. Read the [capture limitations](docs/operacion.md).

<!-- check: tools -->
## Utilities and tests

[Catalog of fifteen tools](docs/catalogo.md) · [Evidence and limitations](docs/pruebas.md)

```sh
python -m trazo --help
python -m unittest discover -v
python tools/smoke.py
python -m trazo parity README.md README.en.md
```

Additional tests use Chrome and the development dependencies. The video test also needs FFmpeg and FFprobe. It selects a synthetic tab in a disposable profile.

```sh
python -m pip install --only-binary=:all: -r requirements-test.txt
python -m tests.browser
python -m tests.handoff
python -m tests.capture
```

<!-- check: license -->
## Distribution

See [distribution terms](LICENSE). Dependencies retain their licenses. Trazo is independent of assistant vendors.
