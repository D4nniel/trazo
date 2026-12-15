<!-- check: intro -->
# Trazo

[Español](README.md) · [English](README.en.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md)

**Teach a task once. Repeat it on another set of scans.** Trazo lets you reorder a scanned document, review the steps and turn them into a portable skill. The workflow runs locally without a provider account or model requests.

Preview 0.1.0. Internal tests use synthetic inputs. Capture requires a supported desktop browser. The optional control recorder runs on Windows.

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
5. Extract into a new folder. Review instructions and code before installing a skill. Automated replay currently supports interleaving. Rotations, manual changes and external app actions are preserved as reviewable instructions.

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

<!-- check: capture -->
## Record a window

Prepare a window with mock data. Choose **Preparar captura**, select a window or tab and drag over fixed areas in the preview to cover them. Choose **Iniciar grabación**. Pause before sensitive actions. Stop, review and discard unneeded clips. Recordings stay in memory unless you explicitly download them.

Every flagged visual change needs review. Start with synthetic data when a task involves private text. Fixed masks cannot follow scrolling elements. Read the [capture limitations](docs/operacion.md).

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
python -m tests.capture
```

<!-- check: license -->
## Distribution

See [distribution terms](LICENSE). Dependencies retain their licenses. Trazo is independent of assistant vendors.
