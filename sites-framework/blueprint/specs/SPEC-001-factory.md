# SPEC-001 · Factory, evidencia y artefactos

Prioridad P0/P1. Usuarios: operador de agencia, estratega, editor, cliente revisor. Base: CLI/schemas/exportadores de Sites Framework y matriz de 33 familias de Chez.

## Requisitos

- F01. Reconciliar directorios/catálogo sin moverlos. Registrar `source_path`, `canonical_path`, variantes, nicho, conversión, stack, fecha, estado declarado y nivel de revisión.
- F02. Separar `Source`, `Claim`, `Decision` y `Artifact`. Un claim incluye texto, estado (`observed/declared/inference/proposal/pending/demo`), fuentes, fecha y límite de uso. Un score necesita método, denominador y periodo.
- F03. Seleccionar preset por oferta, audiencia y conversión; recomendar base ya disponible. Registrar motivos/excepciones. Un nicho nuevo requiere investigación actual de referencias; nunca compra automática.
- F04. Cada familia de artefacto define entradas obligatorias, dependencias, audiencia, generador o trabajo manual, formatos y checks. La falta de entradas bloquea solo los dependientes.
- F05. Una fuente editable genera HTML/PDF/CSV/XLSX cuando corresponda. La elección de formato no altera cifras, alcance, CTA o estado.
- F06. Renders reproducibles: `input_digest`, versión de plantilla y provider receipt si hubo generación no determinista. Conservar output anterior y mostrar diff; no reescribir documentos manuales silenciosamente.
- F07. Registro de aceptación por versión. Estados: draft, in_review, accepted, superseded, archived. “Publicado” se conserva como evento de destino, no aceptación universal.
- F08. Incluir exportación de conocimiento, fuentes, manifest, manual de arranque y evidencias de QA. No colocar investigación privada bajo raíz pública.

## Contrato propuesto

`Artifact {id, project_id, family_id, schema_version, title, source_ids[], depends_on[], editable_source, representations[{format,path,sha256}], visibility, status, template_version, input_digest, checks[], accepted_by?, accepted_at?}`.

API futura del portal: `POST /v1/projects`, `GET /v1/projects/{id}/artifacts`, `POST /v1/projects/{id}/runs`, `GET /v1/runs/{id}`, `POST /v1/artifacts/{id}/reviews`. Toda mutación tiene rol/scope y versión esperada. La CLI actual `init/validate/render/matrix/audit/pack/verify` continúa; comandos nuevos de artifacts/runs requieren implementación.

## Aceptación

1. Mismo brief validado produce mismos datos y hashes de renders deterministas; timestamp separado del contenido evita falsos cambios.
2. Cambiar una cifra fuente regenera todos sus derivados, dejando versiones anteriores consultables.
3. Fuente desconocida, referencia circular o familia inexistente bloquea con error útil.
4. Aceptar artefacto v2 no aprueba v3 ni activa un servicio externo.
5. Paquetes de tres marcas ficticias no contienen nombres, contactos, medios o dominios de clientes fuente.
6. Campos factuales sin respaldo aparecen pendientes; ningún generador los completa como hechos.
