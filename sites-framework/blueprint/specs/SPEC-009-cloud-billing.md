# SPEC-009 · Cloud, planes y suscripción

Depende de SPEC-006, 007 y 008. Esta capa no está implementada por los proyectos fuente.

## Requisitos

- S01. Alta idempotente de organización y deployment. Estados provisioning/demo/ready/active/suspended/archived; falla de DNS/proveedor no anuncia alta completa.
- S02. Verificar control de dominio antes de asociarlo; unicidad, certificado, canonical URL y rutas. No aceptar un Host arbitrario como tenant autorizado.
- S03. `Plan` y `Entitlement` incluyen módulos, sedes, usuarios/almacenamiento/uso según política. Comprobar en servidor además de UI; habilitar módulo solo si dependencias están implementadas/configuradas.
- S04. Suscripción al software independiente de Stripe/comercio del negocio. Facturas/cargos por SaaS usan cuentas e idempotencia propias. No reutilizar webhook o importe de un pedido como factura de plataforma.
- S05. Eventos de proveedor de billing firmados y deduplicados; comparar cuenta/cliente/subscription. Estados trialing/active/past_due/cancel_at_period_end/cancelled reflejados sin depender del navegador.
- S06. Suspensión gradual definida por contrato: conservar acceso a exportación y datos; resolver pedidos en curso; impedir nuevas funciones de pago según política comunicada. No borrar datos por un webhook de cobro fallido.
- S07. Metering por tenant/capability y periodo; no confundir cuota de uso con autorización de gasto. Alertas previas a límite y ledger de consumo conciliable.
- S08. Cambio de plan y cancelación con fecha efectiva, impacto y política de retención. Portabilidad hacia instancia independiente por exportación documentada.

## API objetivo

`POST /platform/organizations`; `/deployments`; `/domains`; `/subscriptions`; `GET /organizations/{id}/entitlements`; `/usage`; `POST /webhooks/billing/{provider}`. Operations de plataforma auditadas, sin credenciales en respuestas.

## Aceptación

Repetir alta/evento no duplica organización ni suscripción. Falsificar plan en frontend no habilita módulo. Un dominio de B no autentica usuario de A. Caída de billing no inventa pago confirmado ni elimina datos. Cancelación al fin de periodo respeta fecha acordada. Pedidos anteriores siguen conciliables. Cuentas de cobro SaaS y comercio no se cruzan. Ejecutar sandbox de suscripciones, renovación, fallo, cancelación y reintento antes de beta pagada.
