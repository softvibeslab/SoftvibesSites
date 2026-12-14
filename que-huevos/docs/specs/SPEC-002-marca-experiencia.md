# SPEC-002 · Marca, navegación e idiomas

Versión 1 · 2026-12-14 · Qué Huevos

## Estado

Implementado: interfaz ES/EN y componentes responsive. Revisión móvil completa pendiente según QA.

## Objetivo

Permitir que comensales e interesados en licencias encuentren su siguiente paso.

## Entradas y contrato

Contenido global/sede por idioma; tokens CSS; assets originales y medios públicos con derechos pendientes.

## Requisitos

- QH-002-R1: La portada presenta menú/ubicación antes de expansión; la licencia tiene ruta propia.
- QH-002-R2: Al cambiar sede se limpia la selección; se conserva el idioma durante la sesión.
- QH-002-R3: Una foto identificada de Playa no se presenta como Tulum; no insertar testimonios ni cifras inventadas.
- QH-002-R4: Controles con etiquetas, foco visible, mensajes de estado y navegación por teclado.
- QH-002-R5: Noindex en demo; canonical, sitemap y datos estructurados requieren dominio/datos aprobados.

## Criterios de aceptación

- QH-002-A1: La cabecera permite llegar a menú, ubicaciones y licencias desde cada ruta.
- QH-002-A2: ES/EN cambia títulos, navegación y fichas; menú PDF corresponde al idioma y sede.
- QH-002-A3: En 360/390/768/1440 px no hay contenido cortado ni acciones esenciales ocultas; documentar comprobación real.
- QH-002-A4: La página no carga scripts de trackers o fuentes de terceros.

## Evidencia y dependencias

app/public/assets/app.js, site.css y layout.css. Responsable: diseño/QA. Dependencia: SPEC-001 y QH-04/05.

La aceptación comercial corresponde al negocio. Una prueba local no aprueba publicación, integración externa o cobro.
