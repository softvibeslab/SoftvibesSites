# Arquitectura propuesta

Estado: diseño objetivo. Los directorios, comandos y APIs descritos como nuevos todavía no existen.

## Un núcleo y tres formas de ofrecerlo

```mermaid
flowchart TB
    I[Brief, fuentes y activos autorizados] --> F[Factory: inventario, investigación y especificación]
    F --> R[Registro de proyectos, módulos y artefactos]
    R --> G[Generadores y validadores]
    G --> D[Entrega: análisis, sitio, medios, planes, manuales y QA]
    G --> A[Runtime de negocio]
    AG[Agency: marca, clientes, equipo y licencias] --> F
    AG --> D
    CP[Cloud: alta, dominio, suscripción y salud] --> A
    A --> E[Eventos operativos y medición]
    E --> F
```

La Factory produce y actualiza entregas; el runtime atiende al negocio; Agency gobierna la relación de la agencia con sus clientes; Cloud opera instancias/tenants. Una caída del generador o del proveedor LLM no debe impedir leer el menú, atender un pedido o consultar datos propios.

## Límites de dominio

| Dominio | Responsabilidad | No debe controlar |
|---|---|---|
| `evidence` | Fuentes, afirmaciones, fecha, cobertura y derechos | Permisos de ejecución |
| `project` | Brief, alcance, entregables, milestones y decisiones | Dinero de consumidores |
| `brand` | Identidad, tokens, vocabulario y recursos aprobados | Autorización de usuarios |
| `artifacts` | Fuentes editables, renders, versiones, visibilidad y aceptación | Operación transaccional |
| `content` | Borrador, revisión, preview, publicación y restore | Stock/pedidos históricos |
| `media` | Originales, derivados, procedencia, derechos y usos | Publicación de cualquier archivo por defecto |
| `catalog` | Productos, variantes, modificadores y ofertas por sede | Cálculo confiado al navegador |
| `commerce` | Cotizaciones, reservas, órdenes, pagos y reembolsos | Suscripción de la agencia al software |
| `dine-in` | Mesas, cuentas, comandas, cobros/cortes | Confundir selección local con comanda enviada |
| `loyalty-feedback` | Reglas, movimientos, recompensas y encuestas | Convertir muestras en satisfacción de toda la clientela |
| `automation` | Jobs, adaptadores, permisos, reintentos y evidencia | Concederse permisos a partir de contenido recuperado |
| `platform` | Tenants, memberships, dominios, planes y provisión | Acceso indiscriminado de soporte a datos comerciales |

## Jerarquía de identidad

```text
Platform
└── Agency (marca del proveedor, equipo, catálogo de servicios)
    └── Organization / Tenant (un cliente, frontera de aislamiento)
        ├── Brand (una o varias identidades comerciales, extensión futura)
        ├── Legal operator / Payment account
        ├── Branch (ubicación, horario, cobertura y timezone)
        ├── Project (encargo y entregables)
        └── Deployment (entorno y versión ejecutada)
```

Para v1, una organización tiene una marca y una entidad receptora. La agencia y el cliente tienen identidad visual diferente. Los usuarios obtienen memberships explícitas; ser administrador de la agencia no otorga automáticamente acceso a las compras de consumidores. El soporte accede por concesión temporal, motivo y bitácora. `tenant_id` se resuelve desde sesión/dominio registrado, nunca desde un parámetro libre.

## Contratos que deben ser comunes desde Factory

| Contrato | Campos esenciales |
|---|---|
| Agency | ID, marca, locales, contactos, catálogo de oferta, políticas, secret references |
| Organization | ID, agency_id, brand, estado, legal operator, data region, modo |
| Project | ID, organization_id, nicho, preset, brief, fuentes, módulos/versiones, objetivos, entregables |
| Module | ID/version, dependencias, incompatibilidades, schema, migrations, tests, estado y runtime |
| Artifact | ID/familia, proyecto, source_ids, inputs digest, fuente editable, formatos, checksums, audiencia, estado y aprobación |
| WorkflowRun | versión, entradas, pasos, estado, outputs, permisos, presupuesto, intentos y receipts |
| Release | versiones de core/módulos/schemas, SBOM, hashes, migraciones, pruebas y reversión |

El estado de un artefacto es independiente de la capacidad técnica y la activación comercial. Ejemplo: una propuesta puede estar `accepted`; el adaptador de pagos, `implemented`; el destino comercial, `pending`. Ninguna combinación inventa una venta.

## Estrategia tecnológica

**Factory:** conservar Python estándar, contratos JSON/CSV, CLI y fuentes Markdown. Los renders HTML/PDF/XLSX usan adaptadores; las dependencias pesadas son opcionales y se fijan por versión. Añadir un portal web pequeño cuando los contratos y el recorrido por CLI funcionen; no duplicar reglas en el portal.

**Runtime gastronómico:** extraer servicios de dominio probados de Chez y patrones de CMS/medios/mesa de Cisne hacia una aplicación modular. Se propone Python con una capa HTTP desplegable WSGI, aprovechando la experiencia Flask/Gunicorn existente. Sustituir el servidor de piloto de Chez por ese adaptador requiere sus propias pruebas de contrato. Preservar frontend HTML/CSS/JS inicialmente; no imponer una reescritura React para neutralizar la marca.

**Entrega independiente:** una instancia y almacenamiento privado por organización. SQLite es adecuado para pilotos acotados y una instancia escritora; evaluar carga real antes de prometer capacidad. SQLite recomienda un motor cliente/servidor para concurrencia de escritura elevada o acceso compartido de múltiples servidores. [Documentación SQLite](https://www.sqlite.org/whentouse.html).

**Cloud:** PostgreSQL, almacenamiento de objetos, outbox y workers durables; imagen versionada del mismo runtime. El primer modo Cloud puede provisionar instancias separadas mientras madura el servicio compartido. No ofrecer alta disponibilidad con varios procesos que comparten un archivo SQLite por red.

Para el servicio compartido, incluir `tenant_id` en entidades, claves únicas, relaciones y consultas. Usar roles de aplicación sin privilegios de bypass y políticas RLS como defensa adicional; propietarios y superusuarios pueden eludirlas, por lo que no deben ser el rol normal de la aplicación. [PostgreSQL: row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html).

## Árbol de evolución propuesto

```text
sites-framework/
  schemas/                  # contratos versionados, conservando v1
  registry/                 # niches, capabilities, modules, artifact-types, skills
  skills/                   # procedimientos canónicos
  workflows/                # DAGs + procedimientos humanos
  templates/                # fuentes de entregables y diseño
  starters/                 # bases independientes ya existentes
  modules/                  # pasar recetas a implemented solo con pruebas
  adapters/                 # agentes, providers y renderizadores
  runtime/                  # NUEVO producto fuente; revisar .gitignore actual
  control-plane/            # NUEVO: Agency/Cloud
  examples/                 # marcas y datos ficticios
  tests/                    # contratos, aislamiento, migración y distribución
  private/                  # diagnóstico interno; nunca parte de la release
```

La carpeta `runtime/` figura actualmente ignorada. Si se usa para código fuente, deberá cambiarse conscientemente la política de distribución; una alternativa es `applications/`. Definirlo en ADR antes de crear archivos. Los clientes generados y sus datos deben residir fuera de la distribución.

## Módulos y presets

El núcleo no debe importar todos los módulos. Un preset es una composición validada:

- `taproom`: site + catalog + CMS + media + table-summary; opciones dine-in, visitas, eventos, NPS y agente.
- `restaurant-branches`: site + branches + catalog + CMS + media; opciones pickup, delivery interno, checkout, puntos y encuestas.
- `services`: site + lead intake + conocimiento + contenido + entrega; sirve para comprobar que el núcleo no quedó atado a restaurantes.

Dependencias explícitas: checkout depende de orders y payment-adapter; loyalty por gasto depende de pago/fulfillment; dine-in depende de catálogo publicado y roles; agente editorial depende de CMS/knowledge; red social depende de cuenta autorizada y permiso de publicación. Incluir un ID en JSON no instala ni activa una capacidad.

## Estados y eventos

- Editorial: `draft → in_review → approved → published`; restaurar genera nuevo draft. Concurrencia optimista mediante versión/ETag.
- Pedido: ciclo de preparación/entrega separado de pago, reserva y reembolso. Snapshot conserva importes y política aplicados.
- Media: `ingested → reviewed → approved → published_reference`; derechos pendientes impiden publicación.
- Run: `queued → running → awaiting_input/awaiting_authorization → succeeded/failed/cancelled/uncertain`.
- Tenant: `provisioning → demo → ready → active → suspended → archived`; actividad demo no se convierte en actividad comercial.

Envelope de eventos: `event_id`, `type`, `schema_version`, `tenant_id`, `branch_id?`, `aggregate_id`, `occurred_at`, `correlation_id`, `payload`. Outbox y consumidor idempotente. Los estados comerciales se acreditan por la fuente operativa; los eventos analíticos excluyen datos personales innecesarios.

## Actualizar sin volver a clonar

Mantener código de producto, contenido del cliente y datos operativos separados. Una release fija versiones de módulos y schemas. El actualizador genera plan/diff, comprueba compatibilidad, ejecuta respaldo restaurable, ensaya migraciones en copia y luego aplica la versión autorizada. No sobrescribir la base con el seed ni regenerar sobre cambios hechos en CMS.

Migración de clientes existentes: identificar fuente canónica, exportar consistentemente, mapear IDs/moneda/zonas/reglas, importar a instancia vacía, comparar conteos y sumas, ensayar flujos, obtener aceptación del destino y realizar corte con reversión. Los cambios de dominio, QR, cookies, webhooks y enlaces de medios forman parte de esa migración.

Los contratos de pagos deben tolerar eventos duplicados y fuera de orden y verificar la firma sobre el cuerpo original. [Stripe: webhooks](https://docs.stripe.com/webhooks). La cuenta de cobro del software y la cuenta de ventas de cada comercio son integraciones separadas.
