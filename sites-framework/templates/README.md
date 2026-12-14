# Plantillas de trabajo

Copiar únicamente la plantilla necesaria al directorio del proyecto y sustituir campos entre corchetes. Mantener documentos internos fuera de la carpeta pública. Las plantillas vacías no constituyen investigación ni verificación ejecutada.

`project.json`, `sources.json` y `content.csv` usan los esquemas de la distribución y se generan/validan mediante la CLI. `content-matrix.csv` refleja el contrato editorial básico; las otras tablas son anexos de trabajo y no se importan automáticamente.

| Necesidad | Plantillas |
|---|---|
| Encuadre y selección | brief.md, inventario.csv, decision-de-base.md |
| Investigación | research-plan.md, fuente.md, knowledge-base.json |
| Diagnóstico | analisis.md, benchmark.csv, prioridades.csv |
| Estrategia | oferta.md, plan-90-dias.csv, experiment.md |
| Contenido | content-matrix.csv, content-linking.csv, asset-manifest.csv, copy-de-pagina.md |
| Construcción | direccion-visual.md, cms-contract.md |
| Agentes | agent-contract.md, agent-evals.csv |
| Medición | measurement-plan.csv |
| Entrega/release | qa.md, entrega.md, extraction-register.csv, release-checklist.md |

Los ejemplos JSON representan entidades ficticias; no incluir contactos o valores reales antes de confirmar su fuente y uso. Mantener el contrato enriquecido de conocimiento separado de sources.json.
