# Quince utilidades de Trazo

Los módulos se mantienen juntos para reutilizar las pruebas y el mismo motor de documentos. Ejecuta los comandos con el entorno de Trazo activado. Los nombres de los archivos son ejemplos.

| Nº | Herramienta | Dónde usarla y qué comprobar |
|---|---|---|
| 01 | Grabador | Graba una ventana, detén y revisa. Edita cada cambio marcado. Importa controles de Windows cuando estén disponibles. |
| 02 | Editor de escaneos | Amplía las miniaturas, une, intercala, gira por pila, arrastra, selecciona por rango, deshaz y rehace. Guarda una plantilla para repetir con otros archivos. Comprueba el número de páginas omitidas y el informe. |
| 03 | Verificador de habilidades | `python -m trazo check ejemplos/intercalar-escaneos` comprueba nombre, descripción, referencias locales en Markdown y ubicaciones de proyecto comunes. `python -m trazo probe-codex` prueba la detección de una copia temporal de ejemplo. |
| 04 | Borrador de incidencia | En Más herramientas o con `python -m trazo issue`. Usa `python -m trazo reproduce --bug` para reproducir el fallo y quita la última opción para comprobar la corrección. Añade `--missing` para una pila incompleta. El informe es sintético. |
| 05 | Corrección por tomas | En la secuencia pulsa + en el paso anterior al hueco y graba otra toma o abre un WebM o MP4 local. Usa Anotar aquí, completa el texto y pulsa Revisado. Vuelve al final cuando termines. Las tomas permanecen separadas. |
| 06 | Máscaras de privacidad | Selecciona una fuente y cubre cada zona fija en la previa. La salida se codifica a partir del lienzo cubierto. Comprueba el video completo antes de descargar. |
| 07 | Separación por marcadores | En Más herramientas o con `python -m trazo split lote.pdf`. Genera nombres seguros a partir de títulos principales y enumera duplicados. Si un enlace deja de tener destino en una parte, detiene la exportación. |
| 08 | Detección de separadores | Añade `--mode patch` a la orden de separación. Busca barras de anchos alternantes cerca del borde superior o izquierdo. Confirma la orientación y las exclusiones. Es un detector experimental. |
| 09 | Control del README | `python -m trazo docs README.md` comprueba referencias a archivos y algunos argumentos de comandos. `python tools/smoke.py` ejecuta una lista fija de ejemplos propios en una carpeta temporal. |
| 10 | Comparación de PDF | `python -m trazo compare antes.pdf despues.pdf` devuelve código 1 al detectar cambios en páginas, marcadores o enlaces. La acción de GitHub puede comparar versiones de PDF ya registrados. Las políticas de este repositorio excluyen PDF originales. |
| 11 | Paridad de traducciones | `python -m trazo parity README.md README.en.md` compara comandos y destinos de enlaces por sección delimitada con `<!-- check: nombre -->`. La calidad de la traducción requiere revisión editorial. |
| 12 | Prueba sin red | `python -m trazo offline carpeta "click=#iniciar" "see=#resultado"` prueba una aplicación estática propia ya cargada, con y sin conexión posterior. Requiere las dependencias de pruebas. Solo se sirven archivos del directorio indicado. Usa una copia aislada sin datos privados. |
| 13 | Campos de formulario | `python -m trazo fields antiguo.pdf nuevo.pdf` compara nombres y tipos de campos. Sugiere equivalencias para revisión sin copiar valores. Los nombres podrían incluir información privada. |
| 14 | Guía de teclado | Escribe una instrucción de teclado en cada paso y descarga Teclado. Se señalan las instrucciones manuales pendientes. Valida con usuarios antes de afirmar accesibilidad. |
| 15 | Series audibles | `python -m trazo sound datos.csv --column valor --out serie.wav` o Más herramientas. El resultado incluye el audio y una tabla de eventos. Un vacío queda en silencio y el cero tiene frecuencia propia. |

Para separar desde consola, revisa la vista previa y añade `--out partes.zip --confirm HUELLA` a la misma orden, sustituyendo HUELLA por el SHA-256 mostrado. Utiliza un destino nuevo.

Prueba este CSV en la última herramienta.

```csv
mes,valor
enero,0
febrero,
marzo,3
abril,3
mayo,8
```

Las marcas de tiempo y los enlaces a tomas sirven para revisar la sesión. Las guías excluyen los archivos de grabación. Al cerrar la pestaña se pierde la sesión. Puedes guardar los pasos y atajos en un borrador JSON. Las notas importadas siempre requieren revisión. Guarda la plantilla PDF por separado si quieres repetir la edición.
