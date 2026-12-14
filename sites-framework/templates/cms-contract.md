# Contrato CMS

- Starter/runtime: [elección y versión]
- Entidades/IDs: [esquema]
- Roles: [lectura, edición, publicación, administración]
- Estados: [borrador/publicado/revisión/historial]
- Persistencia: [ruta privada o servicio]
- Medios: [tipos, tamaños, derechos, originales/derivados]
- HTML/SEO: [SSR o cuándo reconstruir]

| Operación | Permiso | Precondición | Resultado | Fallo esperado |
|---|---|---|---|---|
| Guardar | [rol] | revisión actual | borrador nuevo | conflicto sin pérdida |
| Preview | [rol] | sesión válida | vista privada | acceso rechazado |
| Publicar | [rol] | revisión actual | público actualizado | publicado anterior intacto |
| Restaurar | [rol] | versión existente | borrador recuperado | no cambia transacciones |
| Exportar | [rol] | alcance autorizado | contenido sin cuentas | acceso rechazado |

Respaldo/restauración: [qué incluye, qué excluye, prueba aislada].

Aceptación: acceso anónimo, CSRF/origen según runtime, dos editores, reinicio, rutas privadas, exportación sin secretos, estado tras falla de escritura.
