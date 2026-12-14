# SPEC-004 · Cotización, pedido, pago y cumplimiento

Versión 1 · 2026-12-14 · Qué Huevos

## Estado

Implementado: recogida y pagos simulados; adaptador Stripe y delivery por API heredados, sin activar.

## Objetivo

Garantizar que el servidor controla precio, stock, cupo y estado de pedido.

## Entradas y contrato

GET /slots; POST /quotes; POST /orders; GET /orders/{token}; POST /demo-payments/{token}; endpoints admin de status/payment/refund/assign. Importes MXN enteros.

## Requisitos

- QH-004-R1: No aceptar precios del cliente; validar modificadores requeridos y límites de cantidad.
- QH-004-R2: Cotización 10 minutos, snapshots de versiones, reserva de stock/cupo en transacción y clave idempotente.
- QH-004-R3: Pago, reembolso y cumplimiento son estados distintos. Un retorno de checkout no prueba pago.
- QH-004-R4: Demo solo loopback y sin Stripe live; pagos simulados pertenecen a la sesión creadora.
- QH-004-R5: No activar delivery sin CP, tarifas, mínimos y operador. No hay pedidos de mesa, POS ni CFDI.
- QH-004-R6: Ventas reales exigen verificación operativa/fiscal y autorización posterior; un operador Stripe por instancia.

## Criterios de aceptación

- QH-004-A1: Alterar precio en request devuelve 400; alterar una oferta invalida cotización previa.
- QH-004-A2: Dos compras simultáneas de la última unidad: solo una se crea.
- QH-004-A3: Webhook falso/duplicado o importe incorrecto no duplica dinero.
- QH-004-A4: Pago tardío de pedido vencido queda en revisión; no activa preparación automática.
- QH-004-A5: Cocina no puede cobrar ni acceder a contactos innecesarios.

## Evidencia y dependencias

app/tests/test_backend.py: precios, concurrencia, pagos, roles y reembolsos; prueba Chrome de pedido Tulum. Responsable: backend/operaciones. Dependencia QH-02/08/09.

La aceptación comercial corresponde al negocio. Una prueba local no aprueba publicación, integración externa o cobro.
