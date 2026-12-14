# Mediahub y conocimiento

**Estado: recipe.** Contrato y guía de implementación; este directorio no contiene un servicio ejecutable ni una integración conectada.

Vincular inventario audiovisual, fichas y contenido derivado.

## Contrato

Una pieza tiene ID, plataforma/origen, fecha, título, derechos, archivo/URL, tipo, duración, texto y estado de revisión. Una idea puede vincular varias piezas con relación y evidencia. Una transcripción automática conserva su etiqueta y no acredita cita revisada.

## Implementación propuesta

1. Normalizar manifiesto y conservar originales privados; producir derivados autorizados.
2. Generar fichas con fuentes y tiempos cuando existan, índice buscable y relaciones verificables.
3. Implementar visor con filtros, paginación/carga diferida y permisos por colección.
4. Derivar matriz editorial desde ideas y activos; registrar aprobación de cada salida.
5. Añadir grafo solo si resuelve preguntas útiles; distinguir enlaces explícitos de inferidos.

## Aceptación

- Cada ficha vuelve a su fuente y activo correcto.
- Conteos concilian por plataforma, piezas e ideas.
- Archivos privados, originales y URLs temporales no se filtran en exportaciones públicas.
- Subtítulos, nombres y relaciones automáticas se identifican como pendientes hasta revisión.
- Fallo de un medio conserva metadatos y navegación.
- Un visitante no consulta colección restringida por ruta directa/API.

## Límite

No incluye descarga masiva, transcripción pagada, RAG alojado ni grafo 3D en funcionamiento. Conectores y derechos se resuelven por proyecto.