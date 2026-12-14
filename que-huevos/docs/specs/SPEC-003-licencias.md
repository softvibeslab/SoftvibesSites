# SPEC-003 · Captación y seguimiento de licencias

Versión 1 · 2026-12-14 · Qué Huevos

## Estado

Implementado en demo: formulario persistente, bandeja owner y estados. No se envían mensajes.

## Objetivo

Dar seguimiento al interés de expansión sin mezclarlo con clientes del restaurante.

## Entradas y contrato

POST /license-leads: name, email, phone, city, experience, timeline, budget, consent, marketing, idempotency_key y honeypot website. GET/PATCH /admin/license-leads: owner; expected_version en cambios.

## Requisitos

- QH-003-R1: Consent debe ser boolean true; marketing separado y false por defecto. Capital puede ser not-defined.
- QH-003-R2: Los rangos no son precio de licencia; no se prometen ROI, exclusividad, apertura o territorio.
- QH-003-R3: Idempotencia por sesión/usuario + clave; un payload distinto devuelve 409.
- QH-003-R4: Máximo 5 solicitudes válidas por IP en 15 minutos; datos de contacto nunca en eventos ni logs.
- QH-003-R5: Solo owner consulta contactos. Gerentes y editores no heredan acceso B2B.
- QH-003-R6: Estados new/reviewing/qualified/meeting/closed con transiciones definidas, control de versión y bitácora. Producción deshabilitada hasta license_capture_approved.

## Criterios de aceptación

- QH-003-A1: Sin consentimiento: 400 y ninguna fila nueva. Doble envío idéntico: mismo ID.
- QH-003-A2: Gerente: 403 en lectura; anónimo: 401.
- QH-003-A3: Dos revisiones sobre versión 1: la segunda devuelve 409.
- QH-003-A4: Sexta solicitud del periodo: 429. Honeypot con contenido: 400.
- QH-003-A5: Confirmación pública indica guardado local y ausencia de envío a la marca.

## Evidencia y dependencias

app/tests/test_que_huevos.py: pruebas license_*. Responsable: expansión + owner. Dependencia: privacidad y protocolo QH-03/06.

La aceptación comercial corresponde al negocio. Una prueba local no aprueba publicación, integración externa o cobro.
