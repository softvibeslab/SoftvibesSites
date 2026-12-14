# SPEC-005 · Lealtad, feedback y medición

Base: Pasaporte de Cisne, ledger/encuestas/briefs de Chez y plan de medición del framework. Depende de identidad y de eventos operativos cuando se use compra/entrega.

## Requisitos

- L01. Configurar política versionada `visits` o `spend`; registrar condición de elegibilidad, periodicidad, límite, recompensa, vencimiento y reversos. No convertir visitas históricas en puntos sin decisión explícita.
- L02. Movimientos inmutables con `event_key` único por organización; balance derivado de ledger. Anulación usa compensación. Repetir un evento no duplica recompensa.
- L03. Política por gasto: emitir una vez al coincidir pago conciliado y fulfillment elegible; excluir conceptos definidos; canje atómico; devolución proporcional acumulada sin duplicar redondeos.
- L04. Política por visitas: check-in verificable, frecuencia limitada y canje de recompensa una vez. Ninguna regla se configura exclusivamente en JS.
- L05. Consentimiento promocional separado del registro/privacidad, con versión, origen y retirada. Un dato registrado no autoriza mensajería automática.
- L06. Encuesta con elegibilidad e ID estable, una respuesta por unidad definida (pedido/visita). Ofrecer ruta de opinión sin filtrar solicitudes de reseña pública por nota.
- L07. NPS = porcentaje de promotores 9–10 menos detractores 0–6; CSAT define escala y criterio. Mostrar respuestas, periodo y alcance. Sin respuestas: N/D, no cero.
- L08. Matriz/brief editorial con audience, pilar, canal, asset, CTA, owner y KPI. `planned`, `draft`, `reviewed`, `scheduled`, `published` no implican que el conector exista. Publicado requiere receipt del canal.
- L09. Distinguir `view`, `intent`, `message_prepared`, `lead_received`, `order_created`, `payment_confirmed`, `fulfilled`, `repeat_purchase`. No atribuir ingresos por un clic a WhatsApp.

## Datos y endpoints

`LoyaltyPolicy`, `LedgerEntry`, `Reward`, `Redemption`, `Consent`, `Survey`, `MetricDefinition`, `EditorialBrief`, `PublicationReceipt`. API: `GET /v1/club`; `POST /v1/redemptions`, `/checkins`, `/surveys`, `/consents`; `GET /v1/metrics`; `GET/POST/PATCH /v1/briefs`.

## Aceptación

Carrera de dos canjes no gasta saldo doble; pago/entrega en orden inverso emite una vez; refund parcial repetido no duplica reverso. Usuario de otra organización no observa balance/encuesta/brief. NPS de sedes se consolida por conteos, no promedio simple de porcentajes. Reportes separan datos demo, producción y escenarios hipotéticos. Exportaciones no contienen PII no requerida y neutralizan fórmulas CSV. CAC/margen no se calculan si faltan costes o denominadores.
