# Guía de operación

## Seleccionar una ventana

1. Prepara un ejemplo ficticio. Usa la opción de pestaña para mantener la captura dentro de esa página. Selecciona una ventana de aplicación solo si todo su contenido es compartible.
2. Pulsa **Preparar captura** y concede permiso en el selector del navegador. Al iniciar la vista previa, la aplicación espera una resolución estable. Arrastra desde una esquina de cada zona que quieras ocultar hasta la opuesta.
3. Pulsa **Iniciar grabación**. El tiempo transcurre mientras la toma está activa. **Pausar** congela la salida. Al reanudar, comprueba primero en la ventana original que el contenido visible sea apropiado.
4. Termina la toma con **Detener**. Si el navegador deja de compartir o cambia la geometría detectada, vuelve a seleccionar la ventana y configura todas las máscaras de nuevo.
5. Reproduce los cambios marcados desde el triángulo junto al paso. Añade el propósito del control, el resultado esperado y la operación de teclado. Pulsa **Revisado**. Repite solo la parte ausente y añádela en la posición correcta. Antes de salir descarga los archivos que necesites.

El detector compara pequeñas imágenes del lienzo protegido. Puede marcar cambios de diseño e ignorar controles pequeños. Las ventanas o pestañas en segundo plano pueden reducir los fotogramas disponibles. Cada toma se detiene al alcanzar aproximadamente quince minutos o 180 MiB. Las importaciones admiten MP4 y WebM de hasta 200 MiB. Los videos importados no se vuelven a codificar ni enmascarar.

## Reconocer controles de Windows

Con .NET Framework 4 y sus bibliotecas de automatización instaladas, ejecuta desde la raíz

```bat
windows\build.cmd
output\Controles.exe
```

Selecciona **Iniciar en 5 s** y activa la aplicación de destino antes de que termine la cuenta. El indicador visible confirma el registro. Solo se aceptan invocaciones de botones y menús con coincidencia exacta en el diccionario bilingüe, dentro del proceso y ventana fijados. Al perder foco termina ese tramo. Cambia de ventana para revisar las acciones y guarda el JSON con un nombre nuevo. El complemento puede omitir controles de procesos secundarios, aplicaciones elevadas y elementos personalizados. Evita usar privilegios elevados.

En el grabador abre **Importar acciones de Windows**. Elige el JSON y revisa cada acción. Los tiempos son relativos a la sesión del complemento. Si grabaste un video aparte, ajusta el orden manualmente. Cuando una aplicación no expone los eventos esperados, añade notas desde el reproductor.

## Usar una habilidad

Descomprime la carpeta revisada en un proyecto de prueba independiente. Los directorios de proyecto admitidos dependen de la versión y la política de cada cliente. Trazo comprueba ubicaciones habituales bajo `.agents/skills`, `.github/skills` y `.claude/skills`. Consulta la documentación del cliente para confirmar la ruta. El comando `check` inspecciona solo archivos. La sonda `probe-codex` utiliza una demostración temporal, sin instalarla en el perfil.

La orden que incluye la habilidad de intercalación presupone un entorno activado con las dependencias del ZIP. Respeta las comprobaciones de entradas y revisa la copia. Si el archivo de destino ya existe, elige una ruta nueva. Ante una acción de envío, borrado o gasto, solicita autorización específica.
