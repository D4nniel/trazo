# Evidencia de la versión preliminar 0.2.0

15 de diciembre de 2026, hora de Lima. Comprobaciones internas en Windows 10 de 64 bits, Python 3.12 y Chrome de escritorio. Entradas ficticias. Este registro mide comportamiento técnico. Faltan pilotos independientes, mediciones humanas de tiempos y validación con usuarios de lectores de pantalla.

## Pruebas repetibles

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

## Estado de los asistentes

| Cliente | Evidencia disponible | Pendiente |
|---|---|---|
| Codex | El validador aceptó el ejemplo. La consulta local `skills/list` detectó la habilidad habilitada en un proyecto temporal. Se ejecutó el programa Python incluido. | Ejecución integral iniciada por el modelo en una conversación nueva. |
| Antigravity | Comprobación estática de ubicación habitual. | Detección y ejecución. |
| Claude Code | Comprobación estática de ubicación habitual. | Detección y ejecución. |
| Copilot | Comprobación estática de ubicación habitual. | Detección y ejecución. |

## Trabajo sin conexión

Se usaron copias locales de dos aplicaciones públicas de prueba. Antes de cortar las solicitudes se esperó a que acabara la carga inicial. El recorrido local y el desconectado completaron las cuatro acciones de cada aplicación. En la primera prueba de Parcel Tide se interrumpió la carga tardía del icono. La revisión del momento del corte permitió separar esa carga del recorrido posterior.

- [Lake by Ear](https://github.com/D4nniel/lake-by-ear), árbol 4567bb14f4cd. Ocultar, comprobar el estado, avanzar y activar reproducción.
- [Parcel Tide](https://github.com/D4nniel/parcel-tide), árbol 7eb3f59ca1bc. Cambiar modo, comprobar estado, cambiar idioma y comprobar el lienzo.

El resultado solo cubre esas interacciones tras la carga inicial. El arranque en frío y la calidad del sonido requieren otras pruebas.

## Próximo piloto

Registra versión, tarea, tipo de entrada, tiempo manual, tiempo asistido con revisión incluida, correcciones, errores y segundo intento. Separa el uso independiente de las pruebas automatizadas. Comparte resultados agregados únicamente con autorización.
