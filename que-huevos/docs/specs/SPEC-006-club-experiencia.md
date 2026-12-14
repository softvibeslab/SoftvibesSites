# SPEC-006 · Club, encuestas y experiencia

Versión 1 · 2026-12-14 · Qué Huevos

## Estado

Implementado como propuesta demo: cuenta, puntos e historial, encuesta NPS/CSAT; canje disponible por API.

## Objetivo

Explorar recurrencia y satisfacción sin inventar una promoción vigente.

## Entradas y contrato

POST /auth/register/login/logout; GET /club; POST /club/consents; canje vía /quotes; POST /surveys por order_token.

## Requisitos

- QH-006-R1: Regla demo: 1 punto/$10 en producto pagado y completado; punto=$1, descuento máximo20%. No oferta comercial aprobada.
- QH-006-R2: Puntos se emiten una sola vez cuando pago y entrega coinciden, en cualquier orden.
- QH-006-R3: Cancelación/reembolso restituye canje y revierte emisión según reglas transaccionales.
- QH-006-R4: Encuesta solo tras entrega y una por pedido. No filtrar a personas descontentas hacia un canal privado ni condicionar reseñas públicas.
- QH-006-R5: Marketing es consentimiento separado. No importar seguidores ni contactos de redes como miembros.

## Criterios de aceptación

- QH-006-A1: Repetir pago/entrega no duplica puntos. Reembolsos parciales repetidos no duplican reversos.
- QH-006-A2: Pedido no completado no permite encuesta; segunda respuesta se rechaza.
- QH-006-A3: Sin respuestas los KPI muestran ND, no una satisfacción fabricada.
- QH-006-A4: Pantallas indican que Club y beneficios requieren aprobación.

## Evidencia y dependencias

app/tests/test_backend.py: ledger, refund, survey; Club/encuesta en app.js. Responsable: operación/marketing. Dependencia QH-10.

La aceptación comercial corresponde al negocio. Una prueba local no aprueba publicación, integración externa o cobro.
