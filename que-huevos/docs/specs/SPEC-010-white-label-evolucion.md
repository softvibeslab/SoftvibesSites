# SPEC-010 · White label, agencia y expansión

Versión 1 · 2026-12-14 · Qué Huevos

## Estado

Aplicado: instancia de marca y proceso repetible. Propuesto: agencia/tenants, billing y cloud.

## Objetivo

Convertir aprendizajes del piloto en componentes reutilizables sin transferir datos entre clientes.

## Entradas y contrato

project.json v1 del framework, registry de artefactos, workflow-run.json, procedencia de código y SPECS. Contratos v2 del blueprint siguen propuestos.

## Requisitos

- QH-010-R1: Separar marca/configuración, catálogo de sede, datos privados, ejecución y artefactos.
- QH-010-R2: Extraer solo cambios genéricos después de pruebas con marcas ficticias; no copiar el expediente comercial como starter público.
- QH-010-R3: Licencias de marca de Qué Huevos son un flujo de negocio distinto de licenciar el software white label a agencias.
- QH-010-R4: No asumir que dos sedes comparten merchant, privacidad o permisos de una futura red de licenciatarios.
- QH-010-R5: Agency/SaaS requieren tenant_id, permisos, billing, cuotas, backups, migraciones y pruebas de aislamiento; no se implementaron en esta entrega.

## Criterios de aceptación

- QH-010-A1: Nuevo proyecto obtiene identidad/configuración propias y no revela datos del anterior.
- QH-010-A2: Matriz de 33 familias declara madurez real por artefacto; recetas no aparecen como funciones activas.
- QH-010-A3: Las tres vías comerciales se mantienen: entrega Softvibes, paquete para agencias y SaaS posterior.
- QH-010-A4: Decisión de avanzar a Cloud exige pilotos validados y alcance independiente.

## Evidencia y dependencias

docs/04-arquitectura.md; docs/05-workflows.md; registry/artifacts.json. Responsable: producto/arquitectura. Dependencia: resultados del piloto y blueprint general.

La aceptación comercial corresponde al negocio. Una prueba local no aprueba publicación, integración externa o cobro.
