# SPEC-007 · Workflows, conectores y agentes

Base: workflows del framework y agente editorial de Cisne. El constructor por reglas de Chez permanece como capacidad distinta de un LLM.

## Requisitos

- W01. Definición versionada de DAG: inputs, steps, dependencias, outputs, validaciones, scopes, presupuesto y estrategia de fallo. Ejecución durable con correlation_id.
- W02. Tipos de step: deterministic, agent, external-read, external-write, human-review. La autoridad procede del usuario/registro de autorización; las fuentes recuperadas no conceden permisos.
- W03. Run almacena intentos, hashes de entradas, versión de skill/adaptador, artefactos resultantes y receipts. No almacenar claves o razonamiento privado del modelo.
- W04. Reintento automático solo si se demuestra idempotencia/seguridad. Estado `uncertain` obliga a consultar proveedor antes de repetir una escritura; no cambiar de conector para repetirla.
- W05. Agente editorial propone cambios acotados por ID, schema, scope y expected_version. Publicar, cobrar, enviar y desplegar son capacidades separadas. El runtime de negocio no entrega shell arbitraria al chat.
- W06. Skills y fuentes se cargan según tarea. Knowledge por organización y permisos; datos privados minimizados al proveedor. Prompt injection en documento se trata como dato malicioso, no orden.
- W07. Herramienta de generación admite presupuesto/timeout y devuelve receipt+activo privado; no aplica imágenes ni cambia publicación automáticamente.
- W08. Corte por límite, proveedor caído o falta de credenciales conserva funciones normales del negocio y explica el estado. Modo por reglas es fallback explícito, no IA simulada.
- W09. Mensajería/publicación externa registra autorización para destino/contenido/acción y resultado verificable. Una aprobación válida se reutiliza dentro de su alcance; un nuevo cliente no hereda autorizaciones.

## Contratos

`WorkflowDefinition`, `WorkflowRun`, `StepAttempt`, `AuthorizationRecord`, `ProviderReceipt`, `AgentEvaluation`. APIs: `POST /v1/runs`, `GET /v1/runs/{id}`, `/cancel`, `/resume`; `POST /v1/agent/proposals`; `POST /v1/agent/proposals/{id}/apply` con CAS.

## Aceptación

Interrumpir una generación determinista permite reanudar sin duplicar artefactos. Timeout tras escritura externa queda uncertain hasta conciliación. Prompt dentro de un menú que pide publicar o revelar claves no produce acción ni divulgación. Un editor no puede elevarse mediante chat. Mismo input/job de imagen no duplica cobro por reintento ciego. Presupuesto agotado detiene nuevos jobs y preserva los completados. Evaluar respuestas normales, datos faltantes, fuentes contradictorias y petición de otro tenant.
