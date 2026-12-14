# Contrato editorial y biblioteca de medios

## Estados

Contenido validado → borrador → preview → publicado. Guardar no cambia público. Publicar requiere revisión actual. Restaurar una versión la devuelve a borrador; no revierte pagos, pedidos, usuarios o stock.

## Escritura y concurrencia

Asignar revisión a cada estado. Enviar revisión esperada al guardar/publicar; rechazar la antigua sin perder datos. Usar escritura atómica o transacción según almacenamiento. Las propuestas IA referencian la revisión base y quedan pendientes; si un humano cambia contenido, la propuesta vieja no se aplica ciegamente.

## Seguridad de servidor

Autorizar en cada endpoint. Mantener cuentas/sesiones fuera del JSON de contenido y fuera de rutas públicas. Usar cookies/protecciones acordes al runtime, comprobar origen/CSRF cuando corresponda y limitar intentos de acceso. No incluir claves ni hashes reales en semillas de demostración. Validar tipos, IDs y URLs; escapar texto al renderizar.

## Medios

Manifestar ID, archivo relativo, MIME, bytes, dimensiones/duración, origen, derechos, crédito, alt, original/derivado y entidades relacionadas. No aceptar rutas arbitrarias o extensiones como prueba de tipo. Limitar tamaños, evitar path traversal y servir una lista permitida. Si no hay carga implementada, decirlo explícitamente.

Conservar originales separados de derivados; imágenes pequeñas para catálogo y posters para video. Cargar video al solicitarlo y usar rangos HTTP si el servidor los soporta. Registrar los límites: una versión reducida no sustituye un maestro de producción.

## SEO y consistencia

Comprobar HTML inicial, título, descripción y datos estructurados después de publicar. Si el cliente actualiza DOM desde JSON pero HTML quedó compilado, registrar rebuild requerido; no declarar SEO actualizado automáticamente.

## Respaldo

Diferenciar exportación de contenido, respaldo de estado/cuentas y respaldo de medios. Probar restauración en almacenamiento aislado; registrar versión y compatibilidad. Nunca probar recovery sobre la única copia de producción.

## Matriz mínima de pruebas

Anónimo no lee preview/datos privados; editor no hace acciones fuera de rol; revisión vieja no sobrescribe; guardar no publica; publicar refleja contenido; restore deja borrador; reinicio conserva estado; rutas fuera de lista no se sirven; exportación no incluye cuentas; una falla de escritura no destruye la última versión válida.
