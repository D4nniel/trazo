<!-- check: intro -->
# Trazo

[![Automated checks](https://github.com/D4nniel/trazo/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/D4nniel/trazo/actions/workflows/ci.yml)

[Español](README.md) · [English](README.en.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

**Record a task and turn it into a guide or a SKILL.md file.** If your scanner saves fronts and backs separately, Trazo can also interleave them, verify the copy and reuse the order on another batch.

![Trazo PDF editor with fictional fronts and backs interleaved from 1 to 6](https://d4nniel.github.io/trazo/vista-editor.png)

| Try it now | What to check |
|---|---|
| [Screen recorder in Spanish](https://d4nniel.github.io/trazo/grabador/) | Jump to step two to see why one missing back blocks the export. Review all seven steps without sharing your screen. |
| [Editor PDF en español](https://d4nniel.github.io/trazo/editor/#es) · [Crear una habilidad](https://d4nniel.github.io/trazo/) · [Calcular el orden](https://d4nniel.github.io/trazo/pdf/) | The Spanish editions of the tools below. |
| [PDF editor](https://d4nniel.github.io/trazo/editor/#en) | Interleave 1, 3, 5 with 6, 4, 2. Select **Check pairs** to compare the first and last sheets. Simulate a missing side, restore it and save the reusable rule. |
| [Skill builder](https://d4nniel.github.io/trazo/en/) · [Scan order calculator](https://d4nniel.github.io/trazo/en/pdf/) | Write a procedure from scratch or check a page sequence without opening a document. |

The web examples work without an account or installation. Your browser handles the editing locally. GitHub Pages may log the visit. Use trusted documents and keep private information out of view. The recorder marks visual changes. Review each instruction before use. Automatic replay covers supported PDF operations.

[Download local app 0.3.0](https://github.com/D4nniel/trazo/releases/tag/v0.3.0) · [Automated checks](https://github.com/D4nniel/trazo/actions/workflows/ci.yml) · [Suggest a reproducible case](https://github.com/D4nniel/trazo/issues/new/choose)

Did it help, or did you get stuck? [Tell us in an optional public form](https://github.com/D4nniel/trazo/issues/new?template=uso.yml). Leave out files, screenshots and personal details.

<!-- check: duplex -->
## Use Trazo Duplex in Codex

Choose the standalone skill or the desktop plugin. To install the plugin, review the [Trazo catalog](https://github.com/D4nniel/trazo/tree/codex) and the included privacy guide. Use a Codex CLI with `codex plugin add`. This downloads from GitHub and adds the catalog to your configuration. The PDF runner requires Python 3.12 and the dependencies listed below.

```sh
codex plugin marketplace add D4nniel/trazo --ref codex
codex plugin add trazo-duplex@trazo-tools
```

In a new local chat, select Trazo Duplex and ask for the synthetic test. The catalog guide explains how to remove the plugin.

### Install only the skill

With Node.js installed, this command copies it into your project and asks which assistant to use. Installation was checked for the Codex and Claude Code folders.

```sh
npx skills add D4nniel/trazo --skill trazo-duplex
```

The [skills](https://github.com/vercel-labs/skills) installer is a third-party tool that sends anonymous install data. Set `DISABLE_TELEMETRY=1` to turn that off. You can also install without it.

Review [the skill](skills/trazo-duplex/SKILL.md) and [its runner](skills/trazo-duplex/scripts/duplex.py) on the main branch. Ask Codex to use `$skill-installer` to install `skills/trazo-duplex` from `D4nniel/trazo`. You can also copy that entire directory into your project's `.agents/skills/` folder. It ships with release 0.3.0 and later.

> Use `$trazo-duplex` to check my two scan stacks. The first back belongs to the last sheet. Show the proposed pairs before creating a new copy.

To try it without an agent, run these commands from the root of this repository in an activated Python 3.12 virtual environment. Package installation contacts PyPI. The test uses temporary synthetic PDFs and checks that an existing copy and an incomplete stack both stop the operation.

```sh
python -m pip install --only-binary=:all: -r skills/trazo-duplex/scripts/requirements.txt
python -I -B skills/trazo-duplex/scripts/duplex.py --self-test
```

Expect `self_test_passed` and the sequence 1 through 6. Pass a web editor template with `--layout`. Omit `--out` to preview counts and example pairs. Check the actual sheets to confirm the sides belong together.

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

<!-- check: maintenance -->
## Maintenance

[D4nniel](https://github.com/D4nniel) is the primary maintainer of Trazo, and handles releases, issues, pull requests and [private security reports](SECURITY.md). Pull requests run the [automated checks](https://github.com/D4nniel/trazo/actions/workflows/ci.yml), and changes are recorded in the [changelog](CHANGELOG.md). Dependabot reviews the dependencies every week and proposes security fixes as soon as they are known.

<!-- check: license -->
## Distribution

See [distribution terms](LICENSE). Dependencies retain their licenses. Trazo is independent of assistant vendors.
