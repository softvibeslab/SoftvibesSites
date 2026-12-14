# Despliegue de demostración

Destino autorizado por el usuario: `quehuevos.softvibes.art`. Instancia dedicada en el VPS existente de Softvibes. No activa pagos, envíos ni operación comercial.

- Código versionado: `/srv/que-huevos/releases/`; enlace `/srv/que-huevos/current`.
- Servicio: `que-huevos.service`, usuario sin login `que-huevos`, Python en `127.0.0.1:8118` detrás de Nginx.
- Datos: `/var/lib/que-huevos`; nunca dentro del directorio público.
- Accesos de equipo: archivo privado generado por primer arranque. Nunca se incluyen en Git ni en ZIP.
- Nginx: un vhost para este subdominio, con HTTPS y límites de conexión/solicitudes. La aplicación protege entregables y APIs de equipo.
- Reporte público: `/informe/`. Entrega completa: `/entrega/`, con sesión de equipo.
- Respaldo diario: timer y directorio privado `/var/backups/que-huevos`. No hay borrado automático; revisar espacio y política de retención con el responsable.

## Secuencia

1. Ejecutar tests, construir informe/QR y generar ZIP limpio.
2. Crear un release nuevo; conservar cualquier release anterior y datos fuera del código.
3. Instalar/validar servicio, probar API por loopback, ejecutar y restaurar un respaldo.
4. Apuntar registro A `quehuevos` a `76.13.231.12` en la zona `softvibes.art`.
5. Instalar vhost HTTP para ACME, emitir certificado con la cuenta ACME existente y comprobar Nginx.
6. Activar vhost HTTPS y comprobar públicamente sitio, informe, menú, sesión, permisos y descargas.

## Actualización y rollback

Antes de actualizar datos o esquema, ejecutar respaldo y probar la nueva versión con una copia. Crear release nuevo y cambiar `current` de forma atómica; reiniciar solo `que-huevos.service`. Si falla, volver al enlace anterior y reiniciar. No restaurar una BD sobre escrituras activas ni borrar releases ajenos. Una migración incompatible necesita su procedimiento propio.

El certificado dedicado se renueva mediante `certbot.timer`; la renovación usa el webroot ACME y necesita un hook de recarga de Nginx. No reemplazar los certificados de otros subdominios.
