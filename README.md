<!-- check: intro -->
# Trazo

[![Pruebas automáticas](https://github.com/D4nniel/trazo/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/D4nniel/trazo/actions/workflows/ci.yml)

[Español](README.md) · [English](README.en.md) · [Seguridad](SECURITY.md) · [Contribuir](CONTRIBUTING.md) · [Cambios](CHANGELOG.md)

*Trazo turns a window recording into a reviewed SKILL.md, and interleaves two-sided scans without uploading them. The full guide in English is linked above.*

**Graba una tarea y conviértela en una guía o un SKILL.md.** Si tu escáner separa los anversos y los reversos, Trazo también puede intercalarlos, verificar la copia y reutilizar el orden con otro lote.

![Editor PDF de Trazo con anversos y reversos ficticios ya intercalados del 1 al 6](https://d4nniel.github.io/trazo/vista-editor.png)

| Prueba ahora | Qué puedes comprobar |
|---|---|
| [Grabador de ventana](https://d4nniel.github.io/trazo/grabador/) | Salta al segundo paso de la muestra. Verás por qué se bloquea la entrega si falta un reverso. Puedes revisar los siete pasos sin compartir tu pantalla. |
| [Editor PDF](https://d4nniel.github.io/trazo/editor/#es) | Intercala 1, 3, 5 con 6, 4, 2. Pulsa **Revisar pares** para comparar la primera y la última hoja. Simula una cara ausente, vuelve a colocarla y guarda la regla. |
| [Crear una habilidad](https://d4nniel.github.io/trazo/) · [Calcular el orden](https://d4nniel.github.io/trazo/pdf/) | Escribe un procedimiento desde cero o calcula la secuencia sin abrir ningún documento. |

**English** · [PDF editor](https://d4nniel.github.io/trazo/editor/#en) · [Skill builder](https://d4nniel.github.io/trazo/en/) · [Scan order calculator](https://d4nniel.github.io/trazo/en/pdf/)

Los ejemplos web se pueden probar sin instalación ni cuenta. La edición se procesa en el navegador. GitHub Pages puede registrar tu visita. Usa documentos de confianza y evita mostrar datos privados. El video marca cambios visuales. Revisa cada instrucción antes de usarla. La repetición automática se limita a las operaciones PDF compatibles.

[Descargar la aplicación local 0.3.0](https://github.com/D4nniel/trazo/releases/tag/v0.3.0) · [Pruebas automáticas](https://github.com/D4nniel/trazo/actions/workflows/ci.yml) · [Proponer un caso reproducible](https://github.com/D4nniel/trazo/issues/new/choose)

¿Te sirvió o te detuviste en algún paso? [Cuéntalo en un formulario público y voluntario](https://github.com/D4nniel/trazo/issues/new?template=uso.yml). Omite archivos, capturas y datos personales.

<!-- check: duplex -->
## Usar Trazo Duplex en Codex

Puedes elegir la habilidad suelta o el complemento de escritorio. Para instalar el complemento, revisa el [catálogo de Trazo](https://github.com/D4nniel/trazo/tree/codex) y la guía de privacidad incluida. Usa una CLI de Codex con `codex plugin add`. La descarga consulta GitHub y añade el catálogo a tu configuración. El programa de PDF necesita Python 3.12 y las dependencias indicadas más abajo.

```sh
codex plugin marketplace add D4nniel/trazo --ref codex
codex plugin add trazo-duplex@trazo-tools
```

En una conversación local nueva selecciona Trazo Duplex y pide la prueba con datos ficticios. La guía del catálogo explica cómo quitar el complemento.

### Instalar solo la habilidad

Con Node.js instalado, este comando la copia a tu proyecto y te pregunta para qué asistente. Se comprobó la instalación en las carpetas de Codex y de Claude Code.

```sh
npx skills add D4nniel/trazo --skill trazo-duplex
```

El instalador [skills](https://github.com/vercel-labs/skills) es de un tercero y envía datos anónimos de instalación. Define `DISABLE_TELEMETRY=1` si prefieres evitarlo. También puedes instalarla sin él.

Revisa [la habilidad](skills/trazo-duplex/SKILL.md) y [su programa](skills/trazo-duplex/scripts/duplex.py) en la rama principal. Puedes pedirle a Codex que use `$skill-installer` para instalar la carpeta `skills/trazo-duplex` del repositorio `D4nniel/trazo`. También puedes copiar esa carpeta completa a `.agents/skills/` de tu proyecto. Está incluida desde la versión 0.3.0.

> Usa `$trazo-duplex` para comprobar mis dos pilas de escaneos. El primer reverso corresponde a la última hoja. Muéstrame las parejas previstas antes de crear una copia nueva.

Para probar sin agente, abre la raíz de este repositorio con un entorno virtual de Python 3.12 activado. La instalación de dependencias consulta PyPI. La prueba usa solo PDF ficticios temporales y comprueba que no se sobrescriba una copia ni se acepte una pila incompleta.

```sh
python -m pip install --only-binary=:all: -r skills/trazo-duplex/scripts/requirements.txt
python -I -B skills/trazo-duplex/scripts/duplex.py --self-test
```

El resultado esperado es `self_test_passed` con la secuencia 1 a 6. Puedes usar la plantilla del editor web con `--layout`. Sin `--out` se muestran los recuentos y las parejas de ejemplo. Comprueba que cada cara pertenece a la hoja correcta.

<!-- check: setup -->
## Inicio rápido

Usa Python 3.12 de 64 bits. Desde la carpeta del repositorio, en Windows ejecuta

```sh
python -m venv .venv
.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.txt
.venv\Scripts\python.exe -m trazo studio
```

Las instalaciones descargan paquetes de PyPI. Después puedes abrir [Abrir Trazo.cmd](Abrir%20Trazo.cmd). En Linux y macOS usa un entorno virtual activado.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python -m trazo studio
```

El servidor elige un puerto en 127.0.0.1. Cierra la pestaña y detén el servidor con Ctrl+C al terminar. Los comandos siguientes suponen el entorno activado.

<!-- check: demo -->
## Prueba con cuatro páginas y repite con seis

1. En **Editor PDF**, observa las pilas 1, 3 y 4, 2. Deja marcada la inversión, pulsa **Intercalar** y verifica que aparezcan 1, 2, 3, 4.
2. Pulsa **Guardar copia**. La herramienta reabre el PDF generado en memoria y compara el renderizado, la orientación y los destinos de enlaces compatibles. Revisa la copia.
3. En **Secuencia** edita los pasos y especifica controles de teclado cuando haga falta. Usa el signo + de una fila para insertar a continuación.
4. Elige **Crear habilidad**. Comprueba que el sentido de los reversos sea el correcto. Sustituye nombres por parámetros, revisa la vista previa y guarda el ZIP. El archivo SKILL.md solo necesita los recursos del ZIP si hace referencia a ellos.
5. Descomprime en una carpeta nueva. Antes de instalar una habilidad revisa las instrucciones, el programa y la plantilla si la incluye. Repite la regla con otro lote. Ante una cara ausente detén el flujo y vuelve a escanear.

Para repetir el ejemplo sin navegador, ejecuta estas órdenes en una carpeta de trabajo nueva. Las rutas de salida deben estar libres.

```sh
python -m trazo demo ejemplos
python -m trazo check ejemplos/intercalar-escaneos
python -m trazo replay ejemplos/6/anversos.pdf ejemplos/6/reversos.pdf copia.pdf
python -m trazo compare copia.pdf ejemplos/6/copia.pdf
```

La siguiente orden debe terminar con código 2 sin generar la copia. Nunca se inventa la cara ausente.

```sh
python -m trazo replay ejemplos/incompleto/anversos.pdf ejemplos/incompleto/reversos.pdf falta.pdf
```

<!-- check: templates -->
## Guarda una edición sin compartir los archivos

Prueba **Unir A y B**, **Girar en grupo** para la pila B a 180° y **Elegir páginas** con `4-3, 1`. La copia debe mostrar 2, 4 y 1 en ese orden, las dos primeras giradas. Abre una miniatura para ampliarla. **Plantillas** guarda las posiciones en JSON. Confirma la omisión de una página antes de aplicar el resultado.

```sh
python -m trazo replay ejemplos/4/anversos.pdf ejemplos/4/reversos.pdf seleccion.pdf --layout ejemplos/seleccion.json
```

Para una selección fija, deben coincidir las cantidades de páginas de entrada. Unir, intercalar y girar pilas completas permite adaptar la regla a otras cantidades. Con una sola entrada, usa la ranura A y omite el segundo PDF en el comando. Los originales se conservan. Una comprobación visual reducida no garantiza que el documento conserve todas sus propiedades.

<!-- check: capture -->
## Grabar una ventana

Prepara una ventana con datos de prueba. Pulsa **Preparar captura**, elige la ventana o pestaña y cubre zonas fijas arrastrando sobre la vista previa. Pulsa **Iniciar grabación**. Pausa antes de cualquier acción sensible. Detén, revisa y descarta las tomas que no necesites. La grabación permanece en memoria salvo que decidas descargarla.

Pulsa **Marcar paso** para señalar un instante que el detector no distinga. Describe cada marca antes de aprobarla. **Borrador de pasos** guarda el texto y los atajos en JSON. Al recuperarlos, los pasos se añaden a la secuencia como notas pendientes de revisión. Revisa el texto antes de guardarlo. Las máscaras fijas no siguen elementos al desplazarte. Consulta [límites de captura](docs/operacion.md).

<!-- check: tools -->
## Utilidades y pruebas

[Catálogo de las quince herramientas](docs/catalogo.md) · [Evidencias y límites](docs/pruebas.md)

```sh
python -m trazo --help
python -m unittest discover -v
python tools/smoke.py
python -m trazo parity README.md README.en.md
```

Las pruebas adicionales requieren Chrome y las dependencias de desarrollo. La prueba de video usa también FFmpeg y FFprobe. Solo selecciona una pestaña ficticia en un perfil desechable.

```sh
python -m pip install --only-binary=:all: -r requirements-test.txt
python -m tests.browser
python -m tests.handoff
python -m tests.capture
```

<!-- check: maintenance -->
## Mantenimiento

[D4nniel](https://github.com/D4nniel) es responsable principal de Trazo. Publica las versiones, revisa incidencias y propuestas, y atiende los [avisos privados de seguridad](SECURITY.md). Las propuestas pasan por las [pruebas automáticas](https://github.com/D4nniel/trazo/actions/workflows/ci.yml) y los cambios quedan en el [historial](CHANGELOG.md). Dependabot revisa las dependencias cada semana y propone las correcciones de seguridad en cuanto se conocen.

<!-- check: license -->
## Distribución

Consulta [las condiciones de distribución](LICENSE). Las dependencias conservan sus licencias. Trazo es independiente de los fabricantes de asistentes.
