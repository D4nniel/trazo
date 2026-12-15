# Cómo contribuir

Elige un problema reproducible. Empieza con una prueba que falle usando material ficticio. Documenta la entrada mínima, el resultado esperado y el obtenido. Repite con un segundo archivo y un caso incompleto.

- Mantén los cambios de alcance pequeño y facilita la revisión de los permisos necesarios.
- Ejecuta los comandos de prueba del README y revisa las dos traducciones.
- Revisa cada archivo preparado con Git. Ejecuta `python tools/guard.py` en tu copia del repositorio. El programa bloquea archivos fuera de la lista admitida y señala posibles secretos sin imprimir la línea afectada. Amplía la lista deliberadamente cuando añadas un módulo.
- Comparte solo ejemplos sintéticos. Evita adjuntar documentos reales, grabaciones, trazas, rutas personales o archivos de configuración local.
- Para cambios de interfaz, prueba navegación con teclado, desplazamiento móvil y casos de error. Deja constancia de las limitaciones.

Antes de etiquetar una versión, registra qué pruebas se ejecutaron, las correcciones y los problemas aún abiertos. Cuenta el uso independiente únicamente con evidencia y permiso.
