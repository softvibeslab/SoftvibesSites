# SPEC-008 · Roles, datos y límites de instancia

Versión 1 · 2026-12-14 · Qué Huevos

## Estado

Implementado: roles y aislamiento por sede. No multitenancy Agency/SaaS.

## Objetivo

Evitar acceso indebido y mezcla de datos al reutilizar código y operar sedes.

## Entradas y contrato

Owner, manager, editor, kitchen, driver y customer; users.branch_ids. Sesión HttpOnly, SameSite, CSRF y Origin. Base privada con permisos del sistema.

## Requisitos

- QH-008-R1: Solo copia técnica saneada; ningún dato, medio, cuenta o contacto del cliente fuente.
- QH-008-R2: Los IDs de sede provienen de configuración validada, no constantes de otro negocio.
- QH-008-R3: Roles server-side; no confiar en botones ocultos. Leads B2B globales exclusivos de owner.
- QH-008-R4: No servir raíz, .local, docs fuente, seed o raw con http.server. /entrega y archivos documentales requieren equipo.
- QH-008-R5: No publicar secretos en ZIP. Modo demo y producción requieren directorios distintos.

## Criterios de aceptación

- QH-008-A1: Otra sede configurable funciona con seed sin cambiar código.
- QH-008-A2: Anónimo no obtiene entrega/media-hub/analisis; traversal devuelve error.
- QH-008-A3: Cocina/reparto no pueden elevarse ni acceder al alcance ajeno.
- QH-008-A4: Escaneo de release no encuentra credenciales, bases, .env reales, rutas absolutas o archivos de otros clientes.

## Evidencia y dependencias

test_backend.py (HTTP/roles/origin); test_brand_branches_are_configured_not_hardcoded; scripts/package.py. Responsable: backend/QA.

La aceptación comercial corresponde al negocio. Una prueba local no aprueba publicación, integración externa o cobro.
