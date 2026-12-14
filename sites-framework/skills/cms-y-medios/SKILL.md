---
name: cms-y-medios
description: "Selecciona e integra un CMS editorial y una biblioteca de medios con contratos verificables. Usar para edición de sitio, borradores, publicación, historial, medios, permisos y migración desde un editor local."
---

# Preparar CMS y medios

## Procedimiento

1. Identificar quién edita, quién publica, qué contenido cambia y dónde se ejecuta. Distinguir prototipo localStorage de servicio autenticado; elegir starter por runtime y necesidad.
2. Definir IDs estables, validación de campos, borrador/publicado, control de revisión y recuperación. Restaurar una versión produce borrador antes de publicar.
3. Mantener cuentas, sesiones, archivos privados y claves fuera del contenido exportable. Aplicar autorización en servidor, no solo ocultar controles.
4. Registrar medios con origen, derechos, tipo, alt, tamaño y derivados. Conservar originales y servir solo rutas permitidas; no mezclar respaldo de contenido con respaldo de archivos/cuentas.
5. Probar acceso anónimo, CSRF cuando corresponda, conflicto de dos editores, preview privada, publicación, restauración y reinicio con almacenamiento temporal.
6. Verificar HTML inicial y metadatos después de publicar. Si el CMS actualiza solo DOM, documentar cuándo reconstruir para SEO. Mantener inventario transaccional y pagos fuera del JSON editorial.

Consultar README del starter para conocer capacidades realmente implementadas. Las recetas de mediahub y comercio requieren implementación adicional y no se activan con una variable.

## Recursos

- [Workflow](../../workflows/08-cms-y-medios.md): entradas, entregables y criterios de salida.
- [Conocimiento](../../knowledge/cms-and-media.md): consultar al resolver decisiones y límites.
- [Plantilla cms-contract.md](../../templates/cms-contract.md).
- [Plantilla asset-manifest.csv](../../templates/asset-manifest.csv).

Resolver los comandos desde la raíz de esta distribución, nunca desde una ruta personal fija. Conservar datos privados del proyecto fuera de las salidas públicas.
