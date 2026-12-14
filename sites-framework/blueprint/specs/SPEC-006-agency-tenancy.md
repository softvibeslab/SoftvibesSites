# SPEC-006 · Agency y aislamiento Cloud

Prioridad necesaria para las vías 2 y 3. Base de referencia: contrato multitenant del framework y diseño existente de MenuVibes. No asumir que su RLS puede copiarse sin adaptar entidades/pruebas.

## Requisitos

- T01. Agency configura marca del proveedor, equipo y oferta. Organization es frontera de datos del negocio; Branch es ámbito operativo dentro de ella. Una cuenta puede tener memberships explícitas en varias organizaciones.
- T02. Resolver tenant a partir de sesión + membresía + dominio/contexto verificado. Rechazar scopes ajenos aunque se envíen en URL, JSON, header o nombre de archivo.
- T03. Todas las entidades del runtime compartido tienen tenant; claves únicas incluyen tenant cuando corresponda. FKs compuestas o validaciones equivalentes impiden referencias cruzadas. Clave idempotente idéntica en A y B no colisiona.
- T04. Aislar también jobs, outbox, vectores/knowledge, cachés, backups, índices, blobs, logs y exportaciones. URLs firmadas ligadas a recurso/tenant/expiración.
- T05. Agencia no accede a datos de consumidores por ser reseller. Soporte por concesión temporal y propósito, auditado y revocable. Platform admin utiliza elevación separada, no token omnipotente en frontend.
- T06. Provisionar organization idempotentemente con datos vacíos o demo explícitos. No reutilizar claves, usuarios o activos de la agencia original.
- T07. Exportación, retención, archivo y eliminación respetan dependencias y política acordada. Un restore por tenant no reemplaza otra organización.
- T08. RLS complementa autorización en servidor; rol runtime sin BYPASSRLS y conexión con contexto transaccional. Reset de contexto al devolver conexión al pool.

## Modelo y API

`agencies`, `organizations`, `brands`, `users`, `memberships`, `branches`, `support_grants`, `domains`, `deployments`, `audit_events`. Membership: user_id, organization_id/agency_id según tipo, rol, branch_ids permitidos, estado. Usuario público/customer no obtiene rol de equipo por registro.

Control plane: `POST /platform/agencies`; `POST /agency/organizations`; `POST /organizations/{id}/memberships`; `POST /organizations/{id}/support-grants`; `POST /organizations/{id}/exports`. Cada ruta tiene matriz de roles explícita y requiere contexto del actor.

## Aceptación

Crear A/B con IDs de producto iguales y usuarios distintos. Probar lectura, escritura, exportación, búsqueda, preview, medios, QR privados, cachés y jobs con IDs intercambiados. Todos los cruces se rechazan sin filtrar existencia/datos. Revocar membership invalida acceso sin esperar indefinidamente al token. Restore de A conserva checksum lógico de B. Repetir alta no duplica recursos. Soporte vencido no permite consultas. Una consulta SQL ordinaria bajo contexto A no retorna B.
