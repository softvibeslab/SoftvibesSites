# SPEC-010 · Calidad, operación y aceptación

Aplica a todas las fases. Las metas siguientes son objetivos propuestos para el piloto; no son SLAs existentes ni resultados medidos.

## Matriz de validación

| Nivel | Comprobación requerida |
|---|---|
| Contratos | Tipos, referencias, dependencias, versiones, fuentes y derechos |
| Unitario/dominio | Importes, caducidad, reglas, estados, permisos y reversos |
| Integración | SQLite/PostgreSQL, HTTP, publicación, media y jobs |
| Transaccional | Última unidad, canje simultáneo, eventos repetidos/desordenados, timeouts |
| Aislamiento | A/B por rutas, consultas, RLS, blobs, caché, búsqueda, jobs, backups/export |
| UX | Móvil/escritorio, teclado, errores, reduced-motion, impresión y flujo por rol |
| Distribución | Instalación limpia, manifest, licencias, ausencia de identidad/secretos ajenos |
| Migración | vN→vN+1, fallo intermedio, snapshot/restore y conciliación |
| Proveedor | Sandbox independiente para pagos/billing/LLM/publicación cuando se habilite |

## Requisitos no funcionales

- Q01. TLS en destinos comerciales; cookies seguras/HttpOnly, CSRF/origen, rotación de sesión y límites de intento. No exponer archivos internos por una carpeta estática amplia.
- Q02. Logs con request_id/tenant/job y mínimos datos; redacción de claves, tokens, direcciones y mensajes sensibles. Acceso a bitácora por scope.
- Q03. Health distingue proceso, DB y workers; readiness no depende de todos los proveedores opcionales. Alertar jobs detenidos, webhooks en error, backups fallidos y pagos pendientes.
- Q04. Carga de piloto acordada: 20 tenants sintéticos, cinco sedes cada uno y ráfaga de 50 solicitudes concurrentes de quote/order; p95 servidor <1 s en endpoints sin proveedor externo y cero violaciones transaccionales. Fijar hardware/dataset y medir antes de admitir volumen superior. El número es escenario de prueba, no capacidad prometida.
- Q05. Objetivo de recuperación inicial Cloud: RPO ≤24 h y RTO ≤4 h para contenido/entrega. Para pedidos/pagos, objetivo RPO ≤15 min con estrategia de logs/backups adecuada y conciliación de proveedor. Probar recuperación antes de ofrecer esos compromisos.
- Q06. Definir disponibilidad contractual después del piloto y de medir presupuesto/capacidad de soporte. No anunciar 99.9% con una única instancia sin recuperación ensayada.
- Q07. APIs versionadas y compatibilidad documentada; rechazar cliente viejo cuando el contrato lo requiera con instrucción de actualización.
- Q08. QA diferencia test ejecutado, evidencia histórica, test bloqueado y caso pendiente. Captura visual no prueba un cobro; test unitario no prueba experiencia móvil.

## Definition of Done de un módulo

Contrato y datos de ejemplo; implementación; prueba positiva y negativa relevante; integración de permisos/scope; observabilidad; migración/rollback cuando aplique; manual; procedencia/licencia; límites de operación; demostración en dos organizaciones sin datos heredados. Solo entonces pasar de `recipe` a `implemented`; `verified` requiere fecha/entorno y pruebas concretas.

## Definition of Done del producto

Una agencia ajena instala la versión, genera dos entregas y opera sus clientes; otro tenant no accede a sus datos; los principales flujos transaccionales sobreviven reintentos y reinicio; una actualización mantiene contenido/órdenes; un backup se restaura; los artefactos permiten rastrear qué se entregó y aceptó. El piloto mide soporte/coste/adopción antes de ampliar canales y nichos.
