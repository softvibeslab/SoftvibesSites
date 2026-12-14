# SPEC-008 · Distribución, actualizaciones y migración

Base: packager/verify del framework, paquete independiente Cisne y backup/restore Chez.

## Requisitos

- R01. Release por lista permitida, versión semántica, manifest SHA-256, dependencias/licencias y resultados de checks. Excluir private, datos, credenciales, historial ajeno, logs y originales sin derechos.
- R02. Instalar en directorio nuevo sin sobreescribir. Doctor verifica runtimes/capacidades sin mostrar secretos. Distinguir herramienta instalada, sesión configurada y conexión probada.
- R03. Código/plantillas, contenido y datos operativos independientes. Un upgrade no importa seed sobre producción ni reemplaza revisiones del CMS.
- R04. `upgrade plan` propuesto produce diff, compatibilidad, migraciones, impacto y reversión. Aplicación posterior solo al destino autorizado. Cambios manuales causan conflicto revisable, no borrado.
- R05. Migraciones con versión, precondiciones y registro transaccional. Cambios incompatibles por patrón expandir/migrar/retirar. Rollback puede requerir restore de snapshot; no prometer downgrade automático de toda transformación.
- R06. Backup consistente de DB, uploads y referencias a objetos; cifrado y ubicación separada según despliegue. Secretos por canal independiente. Restore ensayado en destino temporal antes de aceptar release.
- R07. Importador de legado exige variante canónica y mapping de IDs/estados/moneda/horarios/políticas. Informe de conciliación: conteos, importes, ledger, archivos y permisos. No copiar cuentas demo.
- R08. Agencia obtiene manual de instalación, operación, actualización, soporte, exportación y salida. SBOM/avisos no sustituyen validación de derechos de activos del negocio.

## Aceptación

Extraer release en ruta sin workspace original, generar demo, validar y arrancar runtime con recursos propios. ZIP alterado o con traversal/symlink se rechaza. Upgrade mantiene pedidos/ledger/CMS; fallo a mitad no deja una versión parcial activada. Restore reconstruye pedido, sesión editorial prevista y medio referenciado; no basta que abra SQLite. Cambiar dominio actualiza URLs/QR/cookies/webhooks con pruebas y no altera contenido privado sin autorización.

La revisión de esta sesión no migró ninguna instalación. El plan contempla pilotos sintéticos antes de trasladar producción.
