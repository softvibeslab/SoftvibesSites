# Roadmap, oferta y operación

## Tres productos comercializables

| Producto | Comprador | Qué recibe | Modelo propuesto |
|---|---|---|---|
| Factory Services | Cliente de Softvibes | Investigación, estrategia, sitio/app, contenido, manual y acompañamiento según módulos | Implementación por alcance + mantenimiento/operación opcional |
| Agency Edition | Agencia o consultor | Framework neutral, presets, generadores, runtime, portal, onboarding y soporte | Licencia de uso/distribución definida + actualizaciones + soporte; opción administrada |
| Business Cloud | Negocio | Suscripción a módulos operativos, hosting, actualizaciones y soporte | Base por organización + sedes/módulos/uso; onboarding separado cuando corresponda |

Son tres modelos sobre la misma base; no deben mezclar facturación del software con pagos de consumidores. Una agencia puede vender su implementación y operar instancias propias o contratar Cloud. El derecho a usar el software, modificarlo y sublicenciar entregables debe quedar explícito antes de distribuir Agency Edition.

La licencia actual del framework reserva derechos y no concede automáticamente una licencia pública a terceros. Esa es una tarea de producto/distribución pendiente, no una prohibición de preparar este plan.

## Paquetes por valor

| Paquete | Función | Familias seleccionadas |
|---|---|---|
| Presencia | Explicar oferta y convertir consultas | Investigación, diagnóstico, identidad, landing, enlaces/QR, analítica y entrega |
| Operación | Gestionar una experiencia de compra | Catálogo, sucursales, pedidos, CMS, medios, roles y operación |
| Retención | Conseguir y medir regreso | Club, recompensas, encuestas, contenido y seguimiento autorizado |
| Agencia | Replicar y mantener varias entregas | Marca de agencia, onboarding, licencias, releases, QA y soporte |

Los 33 tipos de entregable forman un catálogo, no una obligación de fabricar 33 piezas para cada cliente. El configurador muestra dependencia, beneficio, coste operativo y criterio de aceptación. Evitar cobrar dos módulos distintos por la misma encuesta o presentar el asistente por reglas como integración LLM.

No fijar tarifas copiando propuestas de Cisne, Chez o Softvibes SER. Estimar coste por investigación, adaptación, QA, infraestructura, almacenamiento/egreso, procesamiento de medios, IA, conectores y soporte. Definir una tarifa después de medir el piloto y el alcance de servicio. Costes externos y consumo variable deben ser visibles.

## Plan por fases

Las estimaciones siguientes son de construcción, no de migración de todos los clientes. Incluyen pruebas y documentación; excluyen contratación, disponibilidad del cliente, configuración de cuentas y revisiones legales externas. No incluyen POS, marketplace, reparto de terceros ni liquidación entre franquicias.

| Fase | Trabajo y entregables | Responsable principal | Esfuerzo técnico estimado | Criterio de salida |
|---|---|---|---|---|
| P0 · semanas 1–2 | Baseline del framework; resolver catálogo/README; ADRs; 33 familias; contrato de módulos y schemas v2 | Producto + arquitectura | 10–15 días-persona | Fuentes/versiones identificadas, alcance aprobado y contratos validados |
| P1 · semanas 3–5 | Generadores de diagnóstico, oferta, plan, matriz, portal, manual y release; temas; selección de preset | Ingeniería + diseño | 20–25 días-persona | Tres marcas ficticias generadas sin edición del core; regeneración coherente |
| P2 · semanas 6–9 | Runtime gastronómico neutral: catálogo/CMS/medios/sucursales; pedidos; mesa; loyalty configurable | Backend + frontend | 30–40 días-persona | Flujos de dos presets superan contratos y pruebas; instancia reproducible |
| P3 · semanas 10–12 | Agency Edition: branding proveedor/cliente, gestión de proyectos, instalador, licencias, actualización y soporte | Producto + full stack | 20–30 días-persona | Operador externo instala y entrega dos clientes sin datos de Softvibes |
| P4 · semanas 13–18 | Cloud beta: PostgreSQL, aislamiento, outbox/workers, dominio, onboarding, entitlements, billing y observabilidad | Plataforma/backend | 45–65 días-persona | A/B isolation suite; altas/webhooks idempotentes; backup/restore por tenant |
| P5 · semanas 19–22 | Piloto administrado, pruebas de carga/recuperación, conciliación, correcciones y runbooks | QA + ingeniería + soporte | 20–30 días-persona | Dos agencias y tres negocios piloto cumplen aceptación y operación sostenida |

Total orientativo: **145–205 días-persona técnicos**, más **20–35 días-persona de diseño, producto y QA especializado**. Calendario nominal de 19–22 semanas con dos perfiles técnicos completos y apoyo parcial; no es una fecha prometida. Con una persona, planificar aproximadamente 9–12 meses según capacidad y alcance. Revisar rangos al cerrar P0 y después del primer runtime neutral.

Parte de P1 se puede comercializar antes de P4 como servicio asistido; Agency puede entregarse como paquete instalable sin prometer todavía SaaS autoservicio. La venta no debe adelantarse a los criterios del módulo incluido.

## Backlog inicial priorizado

| ID | Prioridad | Entregable y dependencia | Aceptación |
|---|---|---|---|
| WL-001 | P0 | Baseline, versiones, fuentes canónicas y reporte documental | Resolver o documentar cada divergencia; conservar cambios ajenos |
| WL-002 | P0 | Schemas comunes; depende de WL-001 | Ejemplos válidos, error útil en referencias o tipos inválidos |
| WL-003 | P0 | Registro de 33 familias y dependencias | Cada familia tiene fuente, generador/manual, rol, estado y QA |
| WL-004 | P0 | Matriz de módulos/presets | Rechazar combinaciones incompatibles y requisitos ausentes |
| WL-005 | P1 | Theme y separación agencia/negocio | Dos marcas visuales sin referencias cruzadas en web/PDF/QR |
| WL-006 | P1 | Generación multi-formato y portal | Cambiar un dato una vez actualiza todos los derivados afectados |
| WL-007 | P1 | Workflow journal y permisos | Reanudar fallo; no repetir un efecto externo incierto |
| WL-008 | P1 | Runtime editorial/CMS/medios neutral | Draft, preview, conflicto, publish, restore y medios privados |
| WL-009 | P1 | Catálogo, sucursales y commerce | Precios servidor, última unidad, idempotencia y estados separados |
| WL-010 | P1 | Dine-in/table-summary y loyalty engines | Cada preset cumple su semántica sin mezclar históricos |
| WL-011 | P1 | Release, actualización y respaldo | Upgrade de vN a vN+1 conserva contenido/órdenes y permite rollback |
| WL-012 | P1 | Agency onboarding y licencia | Instalación independiente, dos clientes, branding y soporte |
| WL-013 | P2 | Tenancy y PostgreSQL | Sin accesos cruzados en DB/API/medios/jobs/exportaciones |
| WL-014 | P2 | Billing/entitlements/domains | Suscripción no habilita módulos no implementados; suspensión gradual |
| WL-015 | P2 | Jobs/conectores/LLM evaluado | Coste, scopes, timeout, audit y pruebas con proveedor sandbox |
| WL-016 | P2 | Piloto y métricas | Medición durante operación real y aceptación por rol |

P0 = bloquea diseño; P1 = necesario para producto replicable; P2 = necesario para SaaS o ampliación. No significa que Cloud sea opcional para el objetivo final: tiene dependencias posteriores.

## Dependencias y decisiones propuestas

- **Base:** Sites Framework; preservar compatibilidad v1 y añadir schemas v2 con migración.
- **Vertical inicial:** gastronomía. Validar además un preset de servicios para evitar generalización falsa.
- **Operación inicial:** una instancia por cliente. Cloud compartido entra después de contratos y aislamiento.
- **Payments:** una entidad receptora por organización al inicio. Diferentes operadores/franquicias se cotizan como extensión.
- **Provider IA:** opcional; mantener interfaz genérica y modo sin modelo. La selección definitiva depende de coste y evaluaciones.
- **Distribución:** Agency instalable + Cloud administrado; definir licencia y soporte antes de vender redistribución.
- **Primeros pilotos:** dos agencias y tres negocios, seleccionados por disponibilidad operativa y datos validados. Son objetivos de piloto, no clientes confirmados.

## Métricas de producto

| Métrica | Definición | Meta de piloto propuesta |
|---|---|---|
| Tiempo de preparación | Horas activas desde brief completo hasta paquete revisable | Reducir ≥50% frente a tres entregas base comparables |
| Reutilización | Entregables sin cambios al core / entregables totales | ≥80% en los presets iniciales |
| Consistencia | Conflictos entre formatos por release | Cero en campos críticos: precio, contacto, alcance y estado |
| Aislamiento | Casos A/B que filtran o mutan datos ajenos | Cero |
| Portabilidad | Instalaciones limpias completadas por otra persona | 2/2 agencias piloto |
| Recuperación | Restauraciones verificadas dentro del objetivo acordado | 100% en ensayos del piloto |
| Calidad operativa | Órdenes/pagos/ledger inconsistentes por fallo del sistema | Cero casos sin conciliación y resolución |
| Economía de servicio | Ingreso menos costes directos medidos por cliente | Establecer baseline; fijar objetivo tras primer mes |

No afirmar ahorro, margen, NPS o ingresos antes de medirlos. El retorno del producto depende de adopción, calidad y soporte además del número de artefactos generados.

## Fuera de la primera versión

POS/CFDI, reparto externo, inventario de recetas y costo primo, marketplace con split payments, migración de toda la cartera, voz omnicanal y publicación masiva automática. Se conservan como extensiones independientes. Un caso de uso o una herramienta disponible no justifica incorporarlos al núcleo.
