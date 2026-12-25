# Privacidad y seguridad

## Avisar de una vulnerabilidad / Report a vulnerability

Abre la [pestaña Security de GitHub](https://github.com/D4nniel/trazo/security) y pulsa **Report a vulnerability**. El informe es privado. Evita publicar los detalles en una incidencia. Indica la versión, los pasos y el efecto observado con un archivo ficticio.

Open the [Security tab on GitHub](https://github.com/D4nniel/trazo/security) and select **Report a vulnerability**. The report is private. Please avoid public issues for this. Include the version, the steps and the observed effect with a fictional file.

| Versión / Version | Recibe correcciones / Supported |
|---|---|
| 0.3.x | Sí / Yes |
| 0.2.x y anteriores / and earlier | No. Actualiza a la última / Please update |

Los cambios de seguridad se anotan en [CHANGELOG.md](CHANGELOG.md).

## Antes de grabar

Usa datos ficticios y ventanas que puedas compartir. Cierra notificaciones y gestores de contraseñas. Evita escribir credenciales durante una toma. Solicita permiso a las personas involucradas. El selector solo admite pestañas o ventanas identificables. Seleccionar una ventana de navegador puede captar otras pestañas que abras dentro de esa misma ventana. Para una sola página, selecciona la pestaña concreta.

## Flujo de datos

- El contenido de pantalla llega al navegador mientras compartes. La salida del grabador es un lienzo con rectángulos opacos aplicados antes de la codificación WebM. Se excluye el sonido. La imagen fuente sin cubrir puede existir en la memoria del navegador y verse al preparar las máscaras.
- Las máscaras son fijas y un cambio de tamaño detectado termina la toma. Una ventana puede cambiar de contenido sin variar su geometría. Si cambia la disposición, detén y vuelve a seleccionar. El navegador y el sistema pueden conservar memoria, descargas o historial.
- Los PDF, la tabla CSV y los pasos revisados se procesan mediante solicitudes a 127.0.0.1. Las rutas HTTP están limitadas al estudio. Las operaciones requieren origen, host y un valor aleatorio por sesión. Un proceso local malicioso o una extensión con acceso a la página pueden seguir leyendo datos. Usa una sesión de confianza.
- El complemento de Windows solo admite botones y menús de la ventana elegida. Exporta códigos fijos y tiempos. La aplicación compara temporalmente el nombre accesible del control. Evita procesos ajenos y no lo ejecutes como administrador.
- Los nombres de archivo del editor no entran en la habilidad. Se revisan campos de texto con filtros conservadores y se exige revisión humana. Una clave con formato desconocido o información escrita en lenguaje natural puede pasar esos filtros. Comprueba el ZIP y los textos completos antes de compartir.
- Un PDF de salida, el ZIP de partes, un informe de campos o una grabación pueden contener datos originales. El editor conserva contenido del PDF y algunos enlaces. No sirve para anonimizar ni sanear PDF. Utiliza documentos de confianza. Se rechazan varios tipos de acciones activas, adjuntos y PDF cifrados. Archivos especialmente construidos pueden agotar memoria o tiempo de proceso.
- Los comandos de instalación, actualización y GitHub Actions necesitan red. El estudio no usa telemetría ni modelos remotos. La sonda opcional inicia el binario local de Codex en un directorio temporal y consulta el listado de habilidades. La prueba de aplicaciones estáticas requiere código propio revisado y un navegador separado.

## Mantenimiento

Mantén navegador, Python y dependencias actualizados. Antes de difundir una versión, revisa el índice, los cambios y los archivos de distribución. El verificador local inspecciona el índice actual, sin cubrir el historial de Git ni todos los formatos posibles de secreto. El flujo de GitHub usa permisos de lectura, acciones fijadas a commits y ejemplos sintéticos. Las dependencias del programa portátil se fijan en [un solo archivo](skills/trazo-duplex/scripts/requirements.txt) que usan la aplicación, las pruebas y cada habilidad exportada.

Si sospechas una filtración, deja de compartir y revoca o rota las credenciales afectadas desde el proveedor. Avisa por el formulario privado enlazado al inicio.
