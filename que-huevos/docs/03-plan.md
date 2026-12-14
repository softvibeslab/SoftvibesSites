# Plan de ejecución y validación

El piloto local materializa la propuesta. Para convertirlo en una operación comercial se propone un ciclo de **seis semanas desde la aprobación de datos y alcance**, con un desarrollador, diseño/QA parcial y un responsable del negocio disponible para validar. Es una estimación de trabajo, no un compromiso de fecha ni cotización. La plataforma Agency/SaaS del blueprint general permanece como iniciativa posterior.

## Entrega actual y siguiente hito

Actual: investigación pública, selección de base, diseño, instancia local, flujos de prueba, documentación, SPECS y paquete portable. Siguiente hito: una revisión del negocio que resuelva los datos P0 y permita seleccionar un alcance de publicación. No requiere migrar los proyectos de origen ni activar todas las capacidades a la vez.

| Etapa | Tiempo estimado | Entregable | Responsable | Condición de salida |
|---|---|---|---|---|
| 0. Validación operativa | 3–5 días hábiles | Matriz de hechos aprobada por sede | Negocio + PM | Menú, horarios, empaque, contactos y responsables confirmados |
| 1. Sitio y captación | Semana 1–2 | Web ES/EN, menú, ubicaciones y formulario B2B revisados | Dev + diseño + negocio | QA móvil, contenido y privacidad aceptados; prueba de solicitudes |
| 2. Entrega de pedido | Semana 3 | Piloto controlado de pickup | Dev + operaciones | Stock/cupo, impresión o protocolo de atención, cancelaciones y responsable claros |
| 3. Pago y conciliación | Semana 4 | Integración test del receptor aprobado | Dev + operador | Webhooks, importes, reembolsos y fallos validados en test; autorización independiente para live |
| 4. Contenidos y seguimiento | Semana 5 | Calendario y seguimiento B2B con responsables | Marketing + expansión | SLA definido; estados trazables; ningún envío sin consentimiento |
| 5. Medición y ajuste | Semana 6 | Informe de baseline y decisiones | PM + negocio | Datos propios suficientes; decisión sobre Club, reparto y expansión |

## Backlog priorizado

| ID | Prioridad | Trabajo | Dependencia | Esfuerzo estimado | Aceptación |
|---|---|---|---|---|---|
| QH-01 | P0 | Resolver teléfonos, horarios y sedes | Negocio | 4–8 h | Una fuente operativa aprobada por cada dato |
| QH-02 | P0 | Confirmar selección/menú completo y empaque | QH-01 | 8–16 h | Precios y variantes firmados por responsable; reglas por sede |
| QH-03 | P0 | Identificar operador, privacidad y derechos | Negocio | 6–12 h técnicas + revisión externa | Documentación de aprobación; activos autorizados |
| QH-04 | P0 | QA visual y accesibilidad del piloto | UI | 12–20 h | Recorridos a 360/390/768/1440, teclado, foco y errores |
| QH-05 | P1 | Aprobación de copy ES/EN y estructura SEO | QH-01/02 | 8–14 h | Textos y metadatos por idioma/sede |
| QH-06 | P1 | Activar recepción B2B y responsable de atención | QH-03 | 8–16 h | Captura aprobada; SLA y contacto; recuperación/exportación probadas |
| QH-07 | P1 | Endurecer hosting, backups y monitoreo | QH-03/04 | 16–28 h | Restauración, HTTPS y rutas privadas verificados |
| QH-08 | P1 | Protocolo operativo de pickup | QH-02 | 12–24 h | Cocina acepta y entrega sin perder ni duplicar pedidos |
| QH-09 | P1 | Checkout test y conciliación real | QH-03/08 | 16–32 h | Pago correcto, falso, duplicado, tardío y reembolso probados |
| QH-10 | P2 | Decidir Club y condiciones | Datos de recurrencia | 6–12 h | Regla financiable y aprobada; consentimiento independiente |
| QH-11 | P2 | Preparar y aprobar contenido de 4 semanas | Activos autorizados | 12–20 h | Calendario y briefs con sede/CTA, sin publicar automáticamente |
| QH-12 | P2 | Medición comercial y tablero | Instrumentación aprobada | 10–18 h | Numeradores/denominadores y origen documentados |
| QH-13 | P3 | Delivery propio / integraciones POS | Cobertura, tarifas, acceso API | Descubrimiento 8–16 h | Decisión de integración y estimación separada |
| QH-14 | P3 | Multioperador/Agency/SaaS | Evidencia del piloto | Iniciativa separada | Tenant, aislamiento, contratos, billing y migración definidos |

Estos intervalos orientan capacidad; no se suman como una promesa contractual. Revisión de marca, proveedores, acceso a cuentas y validación comercial pueden ampliar el calendario. El piloto no requiere contratar herramientas para revisarse localmente.

## Medición de las dos prioridades

Restaurante: visitas al menú por sede, clics a indicaciones, clics a canales oficiales; después pedidos aceptados, pagos conciliados, cumplimiento, cancelación y encuesta. Licencias: visitas, inicio, solicitud guardada, revisión, calificación, reunión y resultado registrado por expansión. La conversión exige sesiones/periodos comparables; los conteos locales actuales no son visitantes únicos.

Baseline: ND hasta disponer de datos reales. Objetivos iniciales de proceso propuestos: 100% de solicitudes con responsable; 0 cobros duplicados; 0 mezclas de catálogo entre sedes; toda publicación con revisión y derechos. El negocio deberá elegir objetivos de ventas y tiempos de atención usando su capacidad y datos históricos.

## Revisión concreta del negocio

La reunión de aceptación debe recorrer: menú Playa, menú Tulum, un pedido ficticio, una solicitud B2B, un cambio editorial y un reporte. Al terminar, dejar decisiones en docs/decisiones.md. La autorización de publicar, conectar cuentas o cobrar será específica y posterior; este plan no la sustituye.
