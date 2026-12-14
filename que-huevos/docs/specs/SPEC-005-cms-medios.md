# SPEC-005 · CMS, medios y publicación

Versión 1 · 2026-12-14 · Qué Huevos

## Estado

Implementado: versiones, revisión, publicación local, biblioteca, briefs; captación de derechos pendiente.

## Objetivo

Permitir cambios editoriales sin alterar operación ni sobrescribir trabajo ajeno.

## Entradas y contrato

GET/PUT /cms/content; POST /cms/submit, publish, restore; GET /cms/preview; biblioteca /cms/media y briefs /cms/briefs. Scope global o sede; lang es/en.

## Requisitos

- QH-005-R1: Guardar crea borrador; submit crea revisión; publish requiere revisión y rol con permiso.
- QH-005-R2: expected_version obligatorio; restaurar crea borrador y conserva publicación actual.
- QH-005-R3: Owner global; manager/editor solo sedes autorizadas; editor no aprueba.
- QH-005-R4: Medios subidos requieren MIME/firma/estructura válida; SVG/HTML subidos no admitidos.
- QH-005-R5: Para publicar un medio de biblioteca: fuente HTTPS, autor, alt y evidencia de derechos. Los assets locales iniciales se usan solo en piloto y requieren aprobación previa a publicación comercial.

## Criterios de aceptación

- QH-005-A1: Guardar título no cambia portada publicada hasta aprobar.
- QH-005-A2: Dos editores sobre misma versión producen 409 en el segundo guardado.
- QH-005-A3: Editor no puede publicar; gerente no puede escribir global.
- QH-005-A4: Upload adulterado o enlace fuera de biblioteca/activos se rechaza.
- QH-005-A5: Restauración conserva trazabilidad y pedidos existentes.

## Evidencia y dependencias

app/tests/test_backend.py: CMS, upload y scopes. UI: app/public/assets/team.js. Responsable: editor/owner. Dependencia: derechos QH-03.

La aceptación comercial corresponde al negocio. Una prueba local no aprueba publicación, integración externa o cobro.
