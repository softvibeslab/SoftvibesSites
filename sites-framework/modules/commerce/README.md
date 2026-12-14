# Comercio y pedido conversacional

**Estado: recipe.** Contrato y guía de implementación; este directorio no contiene un servicio ejecutable ni una integración conectada.

Un catálogo con consultas, órdenes, reservas y pagos separados.

## Contrato

Mantener product_id y variant_id estables. Precio, moneda, cantidad, disponibilidad y stock se validan en servidor. Una consulta puede preparar un mensaje sin reservar inventario. Reservar y cobrar son transiciones distintas con expiración, idempotencia y registro verificable.

## Implementación propuesta

1. Elegir plataforma transaccional y proveedor compatible con el negocio.
2. Compartir catálogo entre consulta asistida y checkout; mantener contenido editorial fuera de órdenes/stock.
3. Crear reserva dentro de una operación atómica; impedir dos compradores sobre la última unidad.
4. Crear sesión de pago con referencia de orden y clave de idempotencia. Confirmar por webhook autenticado y/o consulta al proveedor, nunca por pantalla de retorno.
5. Modelar rechazo, expiración, cancelación y reembolso parcial/completo sin duplicar descuentos o devoluciones.

## Aceptación

- Dos compras simultáneas de una pieza producen como máximo una reserva válida.
- Repetir evento no duplica cargo, pedido o reducción de stock.
- Reserva vencida libera disponibilidad; pago tardío sigue política explícita.
- Total del navegador manipulado se recalcula o rechaza.
- Consulta sin número confirmado permite copiar y no finge recepción.
- Simulador local no acepta datos de tarjeta ni se habilita en producción.

## Límite

No incluye pasarela, impuestos, cuenta comercial ni conciliación conectada. Integración real exige pruebas de sandbox y destino autorizados.