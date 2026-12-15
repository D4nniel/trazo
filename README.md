<!-- check: intro -->
# Trazo

[Español](README.md) · [English](README.en.md) · [Seguridad](SECURITY.md) · [Contribuir](CONTRIBUTING.md)

**Enseña una tarea una vez. Repite el procedimiento con otro expediente.** Trazo permite ordenar un escaneo, revisar las operaciones y convertirlas en una habilidad portátil. Funciona en tu equipo, sin cuenta de proveedor ni llamadas a modelos.

Versión preliminar 0.1.0. Pruebas internas con datos ficticios. La ventana de captura necesita un navegador de escritorio compatible. El complemento de controles es opcional y exclusivo de Windows.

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
5. Descomprime en una carpeta nueva. Antes de instalar una habilidad revisa sus instrucciones y su programa. La repetición automática de esta versión aplica una intercalación. Los giros, cambios manuales y acciones de otras aplicaciones quedan como instrucciones revisables.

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

<!-- check: capture -->
## Grabar una ventana

Prepara una ventana con datos de prueba. Pulsa **Preparar captura**, elige la ventana o pestaña y cubre zonas fijas arrastrando sobre la vista previa. Pulsa **Iniciar grabación**. Pausa antes de cualquier acción sensible. Detén, revisa y descarta las tomas que no necesites. La grabación permanece en memoria salvo que decidas descargarla.

Cada cambio visual marcado requiere revisión. Si una tarea depende de texto confidencial, usa una copia ficticia desde el inicio. Las máscaras fijas no siguen elementos al desplazarte. Consulta [límites de captura](docs/operacion.md).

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
python -m tests.capture
```

<!-- check: license -->
## Distribución

Consulta [las condiciones de distribución](LICENSE). Las dependencias conservan sus licencias. Trazo es independiente de los fabricantes de asistentes.
