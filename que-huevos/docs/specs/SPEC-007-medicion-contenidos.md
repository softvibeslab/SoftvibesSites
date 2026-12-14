# SPEC-007 · Medición y sistema editorial

Versión 1 · 2026-12-14 · Qué Huevos

## Estado

Implementado: eventos locales, conteos y briefs; calendario editable. Conectores y campañas no activados.

## Objetivo

Medir los recorridos por separado y producir contenido con sede, fuente y objetivo.

## Entradas y contrato

POST /events admite name, branch_id, channel. GET /admin/funnels solo owner. content.csv incluye pilar/audiencia/formato/canal/CTA/fuente/owner/métrica.

## Requisitos

- QH-007-R1: Lista cerrada de eventos: menu_view, branch_selected, official_order_click, directions_click, license_view/start y social_click. license_submitted nace en servidor.
- QH-007-R2: Eventos no aceptan nombre, correo, teléfono, dirección ni objetos arbitrarios.
- QH-007-R3: Conteos no equivalen a personas únicas ni a ventas de Rappi/WhatsApp.
- QH-007-R4: Calendario propuesto de cuatro semanas; ninguna fecha equivale a programación externa.
- QH-007-R5: Un brief no se publica automáticamente. Aprobación de texto, activo y derechos antes de enviar a una plataforma.

## Criterios de aceptación

- QH-007-A1: Payload de evento con email devuelve400. Funnel anónimo devuelve401.
- QH-007-A2: Dashboard vacío empieza en cero/ND; no se cargan ventas sintéticas para aparentar resultados.
- QH-007-A3: Cada pieza editorial tiene CTA, dueño y métrica; hechos citados tienen source_ids válidos.
- QH-007-A4: Calendario exporta CSV/XLSX/HTML con framework v1 validado.

## Evidencia y dependencias

test_event_whitelist_and_private_funnels; factory/content.csv y exports. Responsable: marketing/analítica. Dependencia: QH-11/12.

La aceptación comercial corresponde al negocio. Una prueba local no aprueba publicación, integración externa o cobro.
