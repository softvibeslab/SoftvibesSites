# SPEC-001 · Fuentes, sedes y menú

Versión 1 · 2026-12-14 · Qué Huevos

## Estado

Implementado: fuentes y catálogo documental. Pendiente: aprobación operativa y menú completo.

## Objetivo

Evitar que un precio, teléfono o descripción de una sede se propague a otra.

## Entradas y contrato

sources.json, knowledge.json, cuatro PDF oficiales y seed.json. Cada hecho tiene ID, estado, source_ids y fecha; cada producto tiene branch_ids, source_id, source_page y precios en centavos.

## Requisitos

- QH-001-R1: Una fuente observada no se convierte automáticamente en approved; conservar contradicciones.
- QH-001-R2: El catálogo público filtra branch_ids y oferta disponible. La API rechaza productos de otra sede incluso si se manipula el navegador.
- QH-001-R3: Playa usa empaque por platillo en la selección; Tulum usa una regla por pedido interpretada del PDF y pendiente de confirmación.
- QH-001-R4: No trasladar Rappi, visitas, seguidores o reseñas a métricas propias de venta.
- QH-001-R5: Los 102 productos son una selección curada, no el menú exhaustivo ni una garantía de stock.

## Criterios de aceptación

- QH-001-A1: Dado avocado toast, al seleccionar Playa se muestra 19000 centavos; Tulum 18700.
- QH-001-A2: Dos unidades en Playa cotizan 4000 de empaque; dos en Tulum 2000, en demo.
- QH-001-A3: Producto Tulum cotizado en Playa devuelve 409.
- QH-001-A4: Cada source_id del menú existe en el registro; cada PDF tiene hash y ruta.

## Evidencia y dependencias

app/tests/test_que_huevos.py: test_branch_catalog_and_packaging_do_not_mix; scripts/check_project.py. Responsable: contenido + operaciones. Dependencia de activación: QH-01/02.

La aceptación comercial corresponde al negocio. Una prueba local no aprueba publicación, integración externa o cobro.
