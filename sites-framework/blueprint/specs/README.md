# Índice de SPECS

Todas las especificaciones describen **comportamiento objetivo propuesto**, salvo referencias expresas al código existente. Los nombres nuevos de comandos/endpoints son contratos a implementar, no funciones disponibles actualmente. Cada requisito debe convertirse en una tarea y una prueba de aceptación.

| SPEC | Alcance | Fase |
|---|---|---|
| [001](SPEC-001-factory.md) | Registro, fuentes, generadores y artefactos | P0–P1 |
| [002](SPEC-002-brand-ux.md) | Identidad, presets y experiencia de entrega | P1 |
| [003](SPEC-003-cms-media.md) | CMS, publicación, catálogo editorial y medios | P2 |
| [004](SPEC-004-commerce.md) | Sucursales, catálogo, pedidos, mesa y pagos | P2 |
| [005](SPEC-005-retencion-medicion.md) | Club, encuestas, contenido y métricas | P2 |
| [006](SPEC-006-agency-tenancy.md) | Agencias, organizaciones, memberships y aislamiento | P3–P4 |
| [007](SPEC-007-workflows-agentes.md) | Ejecución, conectores y agentes | P1–P4 |
| [008](SPEC-008-release-migracion.md) | Distribución, actualización, migración y soporte | P1–P5 |
| [009](SPEC-009-cloud-billing.md) | Provisión Cloud, dominios, planes y suscripción | P4 |
| [010](SPEC-010-calidad-operacion.md) | QA, requisitos no funcionales y aceptación | Todas |

Convenciones: IDs opacos estables; dinero en unidades menores con moneda explícita; UTC para persistencia y timezone por sede; contenido con locale; datos demo aislados; `source_ids` para hechos; errores JSON `{error:{code,message,details?},request_id}`. Las APIs autenticadas resuelven organización desde identidad y contexto autorizado.

Permisos comunes: `platform_admin`, `agency_admin`, `agency_operator`, `org_owner`, `branch_manager`, `editor`, `publisher`, `kitchen`, `server`, `driver`, `analyst`, `customer`. Implementar únicamente roles necesarios para el módulo activo; soporte temporal no equivale a `org_owner` permanente.

Matriz de rastreo: familias → módulos en [entregables.csv](../inventario/entregables.csv); tareas → fases en [roadmap](../05-roadmap.md); base implementada → fuentes en [diagnóstico](../01-diagnostico.md).
