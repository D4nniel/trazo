# Trazo Duplex

**[Español](#español) · [English](#english)** · [MIT](plugins/trazo-duplex/LICENSE) · [GitHub](https://github.com/D4nniel/trazo) · [Privacidad / Privacy](PRIVACY.md)

## Español

Si tu escáner produce dos archivos, uno de anversos y otro de reversos, puedes combinarlos en una copia PDF. Trazo muestra las primeras parejas y la última antes de guardar. Si falta una cara, vuelve al escáner y conserva las caras en blanco.

[Prueba el ejemplo en el navegador](https://d4nniel.github.io/trazo/editor/#es) sin instalar el complemento. Para reutilizar la regla, guarda la plantilla `layout.json` en modo Intercalar. Puedes girar cada pila y elegir si el primer reverso pertenece a la primera hoja o a la última.

### Instalar desde una carpeta

Usa una versión de la CLI de Codex con `codex plugin add`. Descomprime el catálogo completo conservando la carpeta `.agents`. Revisa el [manifiesto](plugins/trazo-duplex/plugin.json), la [habilidad](plugins/trazo-duplex/skills/trazo-duplex/SKILL.md) y el [programa](plugins/trazo-duplex/skills/trazo-duplex/scripts/duplex.py). Desde la carpeta que contiene esta guía ejecuta cada línea por separado. Conserva la carpeta mientras uses el catálogo.

```sh
codex plugin marketplace add .
codex plugin add trazo-duplex@trazo-tools
codex plugin list --marketplace trazo-tools
```

### Primera prueba con datos ficticios

El programa necesita Python 3.12 y tres [dependencias fijadas](plugins/trazo-duplex/skills/trazo-duplex/scripts/requirements.txt). Usa un entorno virtual de confianza. El primer comando descarga paquetes desde el índice de Python que tengas configurado. El segundo solo crea archivos temporales de ejemplo.

```sh
python -m pip install --only-binary=:all: -r plugins/trazo-duplex/skills/trazo-duplex/scripts/requirements.txt
python -I -B plugins/trazo-duplex/skills/trazo-duplex/scripts/duplex.py --self-test
```

Busca `self_test_passed`, seis páginas en orden y dos bloqueos. En una conversación local nueva, selecciona Trazo Duplex e indica el entorno de Python. Prueba con dos pilas ficticias.

> Usa Trazo Duplex con anversos.pdf y reversos.pdf. El primer reverso pertenece a la última hoja y los reversos están boca abajo. Enséñame las parejas y los giros antes de guardar nada.

Con tres hojas debes ver las parejas 1–3, 2–2 y 3–1 y un giro de 180° en los reversos. Una vez revisadas, elige un nombre nuevo para la copia. El programa admite hasta 32 MiB por entrada y 250 páginas en total. Usa escaneos simples de confianza. Evita formularios, documentos firmados y archivos cifrados. Comprueba que las caras pertenezcan a las mismas hojas aun cuando coincidan las cantidades.

[Desinstalar](#quitar--remove) · [Comunicar un problema con datos ficticios](https://github.com/D4nniel/trazo/issues/new/choose)

## English

If your scanner creates one PDF for fronts and another for backs, combine them into a new PDF. Preview the first pairs and the last one before writing. Rescan any missing side and keep blank pages.

[Try the browser example](https://d4nniel.github.io/trazo/editor/#en) without installing the plugin. Save an interleaving template as `layout.json` to reuse it. You can rotate each stack and choose whether the first back belongs to the first or last sheet.

### Install from a folder

Use a Codex CLI version that supports `codex plugin add`. Extract the full catalog including the hidden `.agents` folder. Review the [manifest](plugins/trazo-duplex/plugin.json), [skill](plugins/trazo-duplex/skills/trazo-duplex/SKILL.md) and [runner](plugins/trazo-duplex/skills/trazo-duplex/scripts/duplex.py). Run these commands from the folder containing this guide. Keep that folder while using the catalog.

```sh
codex plugin marketplace add .
codex plugin add trazo-duplex@trazo-tools
codex plugin list --marketplace trazo-tools
```

### Test with synthetic scans

Use a trusted Python 3.12 virtual environment with the three [pinned dependencies](plugins/trazo-duplex/skills/trazo-duplex/scripts/requirements.txt). The first command downloads packages from your configured Python index. The second creates temporary examples only.

```sh
python -m pip install --only-binary=:all: -r plugins/trazo-duplex/skills/trazo-duplex/scripts/requirements.txt
python -I -B plugins/trazo-duplex/skills/trazo-duplex/scripts/duplex.py --self-test
```

Look for `self_test_passed`, six pages in order and two blocked operations. In a new local chat, select Trazo Duplex and specify your Python environment. Try two synthetic stacks.

> Use Trazo Duplex with fronts.pdf and backs.pdf. The first back belongs to the last sheet and the backs are upside down. Show me the planned pairs and rotations before writing anything.

With three sheets, expect pairs 1–3, 2–2 and 3–1 and a 180° turn for the backs. After checking them, specify a new output name. The runner accepts up to 32 MiB per input and 250 pages in total. Use trusted plain scans. Avoid forms, signed documents and encrypted files. Check that the sides match even when counts agree.

[Report a problem with synthetic data](https://github.com/D4nniel/trazo/issues/new/choose)

## Quitar / Remove

Quita primero el complemento y luego el catálogo. Esto conserva tus PDF y el entorno de Python.

Remove the plugin first, then the catalog. Your PDFs and Python environment remain in place.

```sh
codex plugin remove trazo-duplex@trazo-tools
codex plugin marketplace remove trazo-tools
```
