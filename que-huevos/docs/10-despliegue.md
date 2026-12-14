# Informe técnico de despliegue

14 de diciembre de 2026 · Demostración autorizada por el usuario.

## Estado

Aplicación instalada y verificada dentro del VPS de Softvibes. Dominio solicitado: `quehuevos.softvibes.art`. DNS y HTTPS pendientes de confirmación del dominio final y propagación. El conector de Hostinger devolvió que su cuenta no administra `softvibes.art`; el usuario está configurando el registro DNS.

## Publicación preparada

- Sitio, menú por sede, licencias, Club y acceso de equipo.
- `/informe/`: informe ejecutivo público, con hallazgos, alcance, límites y plan.
- `/entrega/`: informes completos, diez SPECS, presentaciones, matrices, calendario y herramientas de revisión; requiere sesión de equipo.
- `/entrega/descargas.html`: ambos ZIP verificados, protegidos por la misma sesión.
- `/media-hub/` y `/analisis/`: protegidos por rol; no se sirve la raíz del proyecto.

## Instalación y operación

Servicio dedicado `que-huevos.service`, usuario sin login, backend en loopback y proxy Nginx del subdominio. Código en releases separados; datos fuera de la raíz pública. Cookies HttpOnly, SameSite y Secure para el origen HTTPS configurado. Los accesos iniciales son aleatorios y permanecen en el archivo privado del servidor.

Respaldo diario habilitado, a las 23:35 de Cancún aproximadamente (04:35 UTC del día siguiente, con hasta dos minutos de variación). Se conserva en el VPS; no equivale a un respaldo externo. No hay purga automática de respaldos. Revisar retención y espacio con el responsable de operación.

## Evidencia

- 42 pruebas automatizadas aprobadas para la versión preparada.
- 109 enlaces del centro de entrega comprobados.
- Paquetes transferidos al VPS y SHA-256 coincidente.
- API remota: 45 productos de Playa y 57 de Tulum, sin mezcla de sede.
- Cotización ficticia de Tulum: avocado toast $187 + empaque $20 = $207 MXN.
- Solicitud ficticia de licencia guardada; consulta por owner disponible.
- Descargas de los dos ZIP: visitante bloqueado; sesión owner autorizada y contenido con hash correcto.
- Credenciales, código backend e investigación no accesibles por rutas públicas.
- Respaldo ejecutado y restaurado en copia temporal: integrity_check correcto y conteos coincidentes.
- Informe observado en Chrome de escritorio; no se amplía la revisión visual a dispositivos no probados.

Los resultados técnicos se conservan en `registry/server-smoke.json`, `registry/server-backup-check.json` y el informe de verificación pública cuando esté disponible.

## Límites

Es una demostración publicada para revisión, no operación comercial. No hay cobros reales, pedidos enviados a cocina, mensajes a la marca ni automatización de redes. Usar datos ficticios. Aprobar condiciones operativas, privacidad, medios, idiomas y accesibilidad antes de activar usos comerciales.

La versión anterior en GitHub permanece como referencia de entrega; los cambios de publicación se incorporan a la misma rama del proyecto, sin merge a `main`.
