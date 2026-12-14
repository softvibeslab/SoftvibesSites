# SPEC-004 · Gastronomía, sucursales y comercio

Prioridad P1. Base: dominio transaccional Chez; operación de mesa Cisne. Alcance inicial: una marca y un operador legal/receptor por organización; MXN/es-MX como primera configuración comprobable, sin anunciar soporte fiscal universal.

## Entidades

`Branch`, `OpeningHours`, `DeliveryZone`, `Slot`, `Category`, `Product`, `Variant`, `ModifierGroup`, `BranchOffer`, `Quote`, `Reservation`, `Order`, `OrderLineSnapshot`, `Payment`, `Refund`, `WebhookReceipt`, `TableAccount`, `CashShift`. Todas con tenant explícito en Cloud; relación padre/hijo no puede cruzar tenants.

## Reglas

- O01. Separar estado documental de sede, estado comercial verificado y habilitación para pedidos. El preset no activa ventas por existir una landing.
- O02. El servidor decide importe, moneda, impuestos configurados, modificadores, empaque, descuento, cobertura, cupo y stock. Cantidades enteras, límites por línea, moneda explícita y cantidades monetarias en unidades menores.
- O03. Un carrito pertenece a una sede/modalidad. Quote versionada/caducable; orden consume quote una sola vez con snapshot y reserva atómica. Duplicado de key+cuerpo devuelve resultado anterior; key con cuerpo distinto responde 409.
- O04. Fulfillment, payment, refund y reservation son estados independientes. La API valida transición por modalidad/rol. Expiración debe ejecutarse con job durable, no depender solo de la próxima visita a API.
- O05. Pickup/delivery usan pedido registrado. `table-summary` solo produce una selección local; `dine-in` crea/importa pedido, agrega cuenta, valida mesero, registra cobro y corte. Importar selección recalcula precio y deduplica.
- O06. El navegador nunca acredita un pago. Webhook firmado vincula cuenta, modo, importe, moneda y orden. Aceptar duplicados y desorden sin duplicar cargos/puntos. Pago tardío pasa a revisión sin preparar automáticamente una orden vencida.
- O07. Reembolso pendiente reserva saldo reembolsable. Resultado incierto conserva misma clave y requiere conciliación; no crear un nuevo reembolso por timeout.
- O08. Cocina recibe datos mínimos; driver solo pedidos asignados; mesero accede a sus cuentas según reglas; manager a sus sedes. Cobros y cambios sensibles quedan auditados.

## API propuesta

`GET /v1/catalog?branch_id=…`; `POST /v1/quotes`; `POST /v1/orders`; `GET /v1/orders/{tracking_token}` con PII minimizada; `POST /v1/orders/{id}/checkout`; `POST /v1/webhooks/payments/{provider}`; `POST /v1/operations/orders/{id}/transitions`; `/payments`, `/refunds`, `/assign`; `POST /v1/table-accounts`; `/lines`, `/close`; `/cash-shifts/{id}/close`.

Entradas de order: quote_id, contacto necesario, modalidad ya cotizada, consentimiento aplicable y clave idempotente. Token público no reemplaza autenticación administrativa. Precio y receptor no llegan como valores confiables del navegador.

## Aceptación

1. Dos solicitudes concurrentes para última unidad producen como máximo una reserva.
2. Alterar precio, sede, quote ajena o modificador se rechaza/recalcula correctamente.
3. Pago antes/después de entrega produce un único resultado financiero elegible.
4. Cinco entregas del mismo webhook no multiplican pago, stock, refund o puntos.
5. Reembolso parcialmente confirmado + otro pendiente no supera el cobro conciliado.
6. Borrador de precio no cambia compra pública; publicación afecta solo cotizaciones nuevas/válidas según versión.
7. Dine-in completa pedido → cuenta → cobro → corte; table-summary no crea orden.
8. Demo rechaza claves live y no puede convertirse por una bandera en base comercial.

Stripe test remoto y casos de interrupción son criterios de activación del módulo; esta revisión solo verificó tests locales. POS, CFDI, riders externos y split payments quedan fuera de este contrato inicial.
