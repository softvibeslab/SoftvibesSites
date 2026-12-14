# SPEC-009 · Empaquetado, respaldo y mantenimiento

Versión 1 · 2026-12-14 · Qué Huevos

## Estado

Implementado: scripts, manifest, hash y verificación local. Hosting/monitoreo comercial pendiente.

## Objetivo

Entregar un paquete reproducible sin arrastrar estado operativo ni depender de rutas de esta Mac.

## Entradas y contrato

START.command, scripts/start.sh, backup.py, package.py, check_project.py, release/manifest y SHA256. Python 3.11+; runtime sin instalación de paquetes.

## Requisitos

- QH-009-R1: ZIP por allowlist; excluir .local, secretos, Git, caches, pruebas temporales y ZIP anidados.
- QH-009-R2: Extraer a otro directorio, iniciar con nueva BD y validar catálogo, roles y fuentes.
- QH-009-R3: Backup usa sqlite3.Connection.backup y copia uploads privados; restauración a directorio nuevo.
- QH-009-R4: No cambiar a producción sobre BD demo ni copiar solo SQLite mientras WAL está activo.
- QH-009-R5: Revisión mensual de enlaces/menús; medios con hash y derechos; registro de cambios. Sin cron externo activado.

## Criterios de aceptación

- QH-009-A1: CRC, rutas y hashes del ZIP coinciden. Arranque limpio crea credenciales nuevas.
- QH-009-A2: Base extraída comienza sin pedidos/leads; fuentes documentales y catálogo coinciden.
- QH-009-A3: Respaldo restaurado supera integrity_check y conserva conteos.
- QH-009-A4: No publicación, deploy, push, mensajes o cargos producidos por los scripts.

## Evidencia y dependencias

scripts/package.py, check_project.py, backup.py; docs/qa.md. Responsable: ingeniería/operación. Dependencia: QA y validación posterior de hosting.

La aceptación comercial corresponde al negocio. Una prueba local no aprueba publicación, integración externa o cobro.
