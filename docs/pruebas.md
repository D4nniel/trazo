# Evidencia de pruebas

Comprobaciones internas en Windows 10 de 64 bits, Python 3.12 y Chrome de escritorio. Entradas ficticias. Este registro mide comportamiento técnico. Faltan pilotos independientes, mediciones humanas de tiempos y validación con usuarios de lectores de pantalla.

## Versión 0.3.0

25 de diciembre de 2026, hora de Lima.

| Caso | Qué se observó |
|---|---|
| Memoria al leer un PDF | Al decodificar 19 MB de datos ASCII85, pypdf 7.4.0 los aceptó y reservó 1795 MB. La versión 7.4.2 los rechazó tras reservar 57 MB. Un PDF con objetos comprimidos llega a ese código al abrirse en Trazo. |
| Motor PDFium | pypdfium2 5.15.2 incluía PDFium 8149 y la 5.16.0 incluye la 8216. La [corrección de CVE-2026-153142](https://pdfium-review.googlesource.com/c/pdfium/+/165810), del 1 de diciembre, aparece en el historial de PDFium entre ambas. No se intentó reproducir el fallo. Todas las pruebas pasan con el motor nuevo. |
| Regresión | `tests/test_pins.py` falla con el código y las versiones de la 0.2.0 y pasa con los de la 0.3.0. Abre un PDF de pocos KB con un límite reducido, sin gastar memoria. |
| Una sola lista de dependencias | La aplicación, las pruebas y las habilidades exportadas instalan las mismas versiones. Las 64 variantes que guarda el editor web contienen pypdf 7.4.2 y pypdfium2 5.16.0. |
| Pruebas unitarias | 25 pruebas correctas. También pasan el recorrido de la aplicación en Chrome, la repetición de los ZIP descargados, la grabación de una pestaña ficticia y la película de demostración. |
| Respuestas de rechazo | En Windows, la aplicación cerraba la conexión sin leer el cuerpo de una solicitud rechazada. La respuesta se perdía entre el 0,1 % y el 4 % de las veces según el tamaño, también en la 0.2.0. La solicitud se rechazaba igualmente. Tras la corrección no se perdió ninguna en 15 913 intentos. `test_rejections_reach_the_client` falló en 12 de 12 ejecuciones sin ella y pasó en 12 de 12 con ella. |
| Revisar pares | El editor web mostró la primera y la última hoja con lotes de 1, 2, 4 y 125 hojas. No hubo solicitudes de red durante la edición. |
| Instalación de Trazo Duplex | El instalador `skills` 1.12.2 copió la habilidad en una carpeta vacía para Codex y Claude Code, y las dos copias pasaron su prueba. La CLI de Codex 0.180.0 instaló el complemento 0.1.1 en un perfil temporal, intercaló lotes de 8 y 20 páginas y lo desinstaló. |

Quedan dos asuntos abiertos.

- Pillow 13.0.0 tiene un fallo en `ImageMath` (CVE-2026-137940). Su proyecto lo califica de gravedad baja y GitHub, de media. Trazo no usa esa función. La corrección llegará con la versión 13.1.0, todavía sin publicar.
- El editor web usa `@embedpdf/pdfium` 2.15.1, de septiembre de 2026, la última publicada. Es anterior a la corrección de CVE-2026-153142. Ese motor se ejecuta aislado en el navegador y sin permiso de red. Usa solo escaneos de confianza.

## Versión 0.2.0

15 de diciembre de 2026, hora de Lima.

### Pruebas repetibles

| Caso | Qué se observó |
|---|---|
| Intercalación | El navegador ordenó cuatro páginas. El programa del ZIP descargado repitió la regla sobre tres, cuatro y cien pares en una carpeta temporal. Las páginas coincidieron con el orden numérico esperado de 1 a 6, de 1 a 8 y de 1 a 200. |
| Plantillas | El ZIP con una selección fija produjo las páginas 2, 4 y 1, con giros de 180°, 180° y 0°. Una entrada de tamaño diferente hizo que se detuviera sin guardar. Se comprobó otra plantilla de un solo PDF. |
| Borradores | Se guardaron las instrucciones sin los archivos. Al abrirlas se conservó el texto previo, las notas exigieron revisión y no se habilitó la automatización PDF. Se rechazó un nombre de archivo de prueba. |
| Fallo de entrada | Con tres frentes y dos reversos, o con cien y noventa y nueve respectivamente, código 2 y cero archivos nuevos. Un segundo intento con el mismo destino conservó los bytes previos. |
| Integridad | La prueba compara los bytes de los originales, vuelve a abrir la salida, comprueba rotaciones y el destino de un enlace interno al reordenar. |
| Grabación | Chrome grabó una pestaña ficticia. Se insertó y revisó una marca manual. En una ejecución con Playwright 1.66, FFmpeg decodificó 65 fotogramas. Las muestras del área cubierta permanecieron oscuras. Las muestras del fondo excluyeron el amarillo durante la pausa y el magenta de otra pestaña. Sin pista de audio. El conteo puede variar. |
| Corrección | Insertar un paso conservó una edición anterior. Una segunda toma se detuvo al cambiar la resolución y pudo descartarse. |
| Privacidad | Se rechazaron textos sensibles simulados. No se incluyó el valor en el error. Se rechazaron solicitudes con origen o cabecera incorrectos. Se comprobó el contenido permitido del ZIP. |
| Controles | Se compiló la utilidad de Windows y pasó su comprobación de clasificación. La interfaz importó dos códigos de prueba y rechazó uno desconocido. La captación real de eventos de programas de terceros sigue pendiente. |
| Separadores | Seis marcadores con títulos conflictivos generaron seis partes distintas. Un ejemplo de siete páginas con dos patrones T dio tres grupos sin separar un QR ni un patrón II. Faltan pruebas con escáneres y hojas inclinadas. |
| Comparación y campos | El cambio de fecha pasó inadvertido deliberadamente. Se detectaron cambios de giro, texto, vínculo y marcador. La prueba de formularios identificó dos candidatos de cambio de nombre y una pérdida sin equivalencia. |
| Mantenimiento | Dos regresiones sintéticas pasan de código 1 a 0. Las pruebas localizaron un comando incorrecto y un destino roto solo en la sección alterada. [GitHub Actions](https://github.com/D4nniel/trazo/actions/workflows/ci.yml) comprueba instalación, documentación, exportación en Chrome y repetición. La grabación se verifica por separado en local. |
| CSV | Se distinguieron muestras de cero y silencio, y se comprobó que el segundo valor repetido incluyera otra señal audible. |
| Pantallas | Se verificó el ancho de la página en 1280, 990, 768, 390 y 360 píxeles CSS. Se inspeccionaron vistas de 1440 y 390 píxeles. El flujo de intercalación acepta teclado. |

Repite la prueba del ZIP inmediatamente después de la prueba del navegador.

```sh
python -m tests.browser
python -m tests.handoff
python -m tests.capture
python -m tests.film
```

La última orden crea una demostración con el propio grabador en una pestaña aislada. Requiere FFmpeg con libx264. Las pruebas de captura usan la selección automática por título exclusiva del perfil de pruebas. En el estudio normal la persona elige y autoriza la fuente.

### Estado de los asistentes

| Cliente | Evidencia disponible | Pendiente |
|---|---|---|
| Codex | El validador aceptó el ejemplo. La consulta local `skills/list` detectó la habilidad habilitada en un proyecto temporal. Se ejecutó el programa Python incluido. | Ejecución integral iniciada por el modelo en una conversación nueva. |
| Antigravity | Comprobación estática de ubicación habitual. | Detección y ejecución. |
| Claude Code | Comprobación estática de ubicación habitual. | Detección y ejecución. |
| Copilot | Comprobación estática de ubicación habitual. | Detección y ejecución. |

### Trabajo sin conexión

Se usaron copias locales de dos aplicaciones públicas de prueba. Antes de cortar las solicitudes se esperó a que acabara la carga inicial. El recorrido local y el desconectado completaron las cuatro acciones de cada aplicación. En la primera prueba de Parcel Tide se interrumpió la carga tardía del icono. La revisión del momento del corte permitió separar esa carga del recorrido posterior.

- [Lake by Ear](https://github.com/D4nniel/lake-by-ear), árbol 4567bb14f4cd. Ocultar, comprobar el estado, avanzar y activar reproducción.
- [Parcel Tide](https://github.com/D4nniel/parcel-tide), árbol 7eb3f59ca1bc. Cambiar modo, comprobar estado, cambiar idioma y comprobar el lienzo.

El resultado solo cubre esas interacciones tras la carga inicial. El arranque en frío y la calidad del sonido requieren otras pruebas.

## Próximo piloto

Registra versión, tarea, tipo de entrada, tiempo manual, tiempo asistido con revisión incluida, correcciones, errores y segundo intento. Separa el uso independiente de las pruebas automatizadas. Comparte resultados agregados únicamente con autorización.
