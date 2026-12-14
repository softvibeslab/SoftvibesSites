# CRM y seguimiento

**Estado: recipe.** Contrato y guía de implementación; este directorio no contiene un servicio ejecutable ni una integración conectada.

Registrar oportunidades y próximas acciones con estados verificables.

## Contrato

Una oportunidad conserva ID, fuente, estado, propietario, siguiente acción, fecha y eventos. Definir criterios de entrada/salida por etapa. Separar contacto, oportunidad, propuesta y cobro; un mismo contacto puede tener varias oportunidades.

## Implementación propuesta

1. Acordar etapas y campos mínimos; conservar categoría de origen desconocido.
2. Integrar recepción autorizada o carga manual; deduplicar por claves apropiadas sin fusionar homónimos automáticamente.
3. Implementar permisos, historial de cambios y tareas con zona horaria.
4. Preparar mensajes como borrador; enviar únicamente con autorización y canal/destino confirmados.
5. Conectar métricas por cohortes y denominadores; separar intención web de oportunidad recibida.

## Aceptación

- Reintentar importación no duplica registros.
- Una transición inválida se rechaza o requiere motivo.
- Usuario sin permiso no exporta datos ni accede a oportunidades ajenas.
- Copiar/abrir mensaje no cambia automáticamente estado a enviado.
- Bajas/preferencias de contacto se respetan en el flujo definido.
- Reportes diferencian propuesta, venta y cobro, y conservan atribución desconocida.

## Límite

No incluye cuenta CRM, automatizaciones de mensajería ni campañas activas. No generar listas de personas para contacto no solicitado a partir de esta receta.