<!-- check: intro -->
# Trazo

[Español](README.md) · [English](README.en.md) · [Seguridad](SECURITY.md) · [Contribuir](CONTRIBUTING.md)

**Enseña una tarea una vez. Repite el procedimiento con otro expediente.** Trazo permite ordenar un escaneo, revisar las operaciones y convertirlas en una habilidad portátil. Funciona en tu equipo, sin cuenta de proveedor ni llamadas a modelos.

**Prueba Trazo en tu navegador** · [Crear un SKILL.md](https://d4nniel.github.io/trazo/) · [Calcular el orden de un escaneo a doble cara](https://d4nniel.github.io/trazo/pdf/)

**English** · [Skill builder](https://d4nniel.github.io/trazo/en/) · [Scan order calculator](https://d4nniel.github.io/trazo/en/pdf/)

Prueba los ejemplos sin cuenta ni instalación. Los campos se procesan en tu navegador. Usa datos ficticios y revisa la vista previa antes de descargar. La grabación y la edición de PDF se realizan en la aplicación local.

[Descargar la versión preliminar 0.2.0](https://github.com/D4nniel/trazo/releases/tag/v0.2.0) · [Pruebas automáticas](https://github.com/D4nniel/trazo/actions/workflows/ci.yml) · [Proponer un caso reproducible](https://github.com/D4nniel/trazo/issues/new/choose)

**Qué se puede repetir.** Una selección de páginas, giros y el orden de uno o dos PDF se convierten en una plantilla. Para enseñar una tarea de otra aplicación puedes grabar una ventana, marcar momentos y exportar instrucciones revisadas. Las acciones externas requieren intervención humana. Los ejemplos usan datos ficticios.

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

<!-- check: license -->
## Distribución

Consulta [las condiciones de distribución](LICENSE). Las dependencias conservan sus licencias. Trazo es independiente de los fabricantes de asistentes.
