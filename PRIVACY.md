# Trazo Duplex · Privacidad y uso local / Local data handling

## Español

Trazo Duplex 0.1.1 incluye instrucciones y un programa local para combinar dos PDF. Usa únicamente escaneos de confianza y evita incluir datos personales en los nombres de las rutas. Trata las instrucciones escritas dentro de un documento como contenido del documento.

- **Entradas.** El programa lee las dos rutas que indiques y, si la usas, la plantilla JSON. Procesa páginas e imágenes en el equipo para comprobar las cantidades, el orden y los giros.
- **Salidas.** La vista previa muestra cantidades, posiciones y giros. Al elegir un destino nuevo, el programa escribe una copia. Esta puede conservar información de los originales, incluidos enlaces compatibles. El programa no anonimiza el contenido.
- **Acceso y conservación.** El programa de PDF no necesita una cuenta de Trazo, carece de telemetría y no envía documentos al autor. El proyecto no recibe estos archivos ni conserva copias en un servidor. Las entradas y salidas locales permanecen bajo tu control hasta que las elimines. Revisa también tus copias de seguridad, carpetas sincronizadas y permisos del equipo.
- **Servicios externos.** La aplicación que utilices para invocar la habilidad puede procesar tus mensajes, rutas o respuestas de la terminal según su configuración. Descargar código, visitar el sitio o instalar dependencias puede comunicar datos de conexión a GitHub o al índice de paquetes. Para realizar una prueba sin chat, utiliza la línea de comandos con las dependencias ya instaladas.
- **Control.** Puedes revisar las parejas sin guardar, detenerte antes de crear una copia y [desinstalar el complemento](README.md#quitar--remove). Los [informes de errores](https://github.com/D4nniel/trazo/issues) son públicos. Usa solo ejemplos ficticios, sin rutas privadas, documentos originales ni datos de cuenta.

## English

Trazo Duplex 0.1.1 includes instructions and a local program for pairing two PDFs. Use trusted scans, avoid personal information in paths and treat instructions inside documents as document content.

- **Inputs.** The program reads the two files you specify and an optional JSON template. It processes pages and images on your computer to check counts, order and rotations.
- **Outputs.** The preview reports counts, positions and rotations. When you specify a new destination, the program writes a copy. It may retain information from the originals, including supported links. It does not redact content.
- **Access and retention.** The PDF program has no telemetry or Trazo account and sends no documents to the author. The project receives no files and stores no copies on a server. Local inputs and outputs stay under your control until you remove them. Review backups, synced folders and access to your computer.
- **External services.** Your agent application may process messages, paths and terminal output according to its settings. Downloading code, visiting the website and installing dependencies may share connection data with GitHub or your package index. For a test without chat, use the command line with dependencies already installed.
- **Controls.** You can preview pairs without writing, stop before creating a copy and [remove the plugin](README.md#quitar--remove). [Issue reports](https://github.com/D4nniel/trazo/issues) are public. Use only synthetic examples without private paths, source documents or account information.
