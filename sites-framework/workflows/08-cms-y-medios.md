# CMS editorial y biblioteca de medios

**Entradas:** roles, contenido editable, runtime, almacenamiento y política de medios. **Salidas:** contrato editorial, configuración local, pruebas y operación.

1. Elegir un starter que satisfaga el runtime; registrar diferencias y límites. No usar autenticación visual/localStorage como administración multiusuario.
2. Definir IDs, esquema, borrador, publicado, revisión, historial y restore. Guardar debe dejar la versión pública intacta; restaurar crea borrador.
3. Aplicar autorización en servidor y proteger escrituras. Mantener contenido exportado separado de cuentas, sesiones y secretos.
4. Catalogar medios con origen, derechos, tipo, alt, bytes, derivados y relación con contenido. Servir solo rutas permitidas y evitar traversal.
5. Probar dos editores con revisión vieja, preview sin sesión, publicación, restore, reinicio y acceso a archivos internos. Usar almacenamiento temporal.
6. Comprobar HTML inicial/SEO y plan de respaldo. Exportar JSON no incluye automáticamente medios ni cuentas; documentar restauración completa.

**Aceptar cuando:** el editor entiende guardar frente a publicar; permisos se cumplen en API; cambios sobreviven reinicio; un rollback no altera órdenes o stock.

**Fallo/reversión:** conservar versión publicada si una escritura falla. Recuperar desde copia verificada y volver a ejecutar pruebas; no sustituir datos reales por semillas de demostración.
