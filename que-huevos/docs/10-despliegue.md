# Informe técnico de despliegue

14 de diciembre de 2026 · Demostración autorizada por el usuario.

## Estado

Aplicación activa en **https://quehuevos.softvibes.art/** con HTTPS válido. Registro A confirmado en los nameservers autoritativos, Cloudflare y Google. Sitio e informe abiertos normalmente en Chrome; rutas HTTPS verificadas también desde el VPS sin fijar la IP. Certificado dedicado de Let's Encrypt, con renovación automática y vencimiento actual el 14 de marzo de 2027.

## Publicación disponible

- Sitio, menú por sede, licencias, Club y acceso de equipo.
- `/informe/`: informe ejecutivo público, con hallazgos, alcance, límites y plan.
- `/entrega/`: informes completos, diez SPECS, presentaciones, matrices, calendario y herramientas de revisión; requiere sesión de equipo.
- `/entrega/descargas.html`: ambos ZIP verificados, protegidos por la misma sesión.
- `/media-hub/` y `/analisis/`: protegidos por rol; no se sirve la raíz del proyecto.

## Instalación y operación

Servicio dedicado `que-huevos.service`, usuario sin login, backend en loopback y proxy Nginx del subdominio. Código en releases separados; datos fuera de la raíz pública. Cookies HttpOnly, SameSite y Secure para el origen HTTPS configurado. Los accesos iniciales son aleatorios y permanecen en el archivo privado del servidor.

Respaldo diario habilitado, a las 23:35 de Cancún aproximadamente (04:35 UTC del día siguiente, con hasta dos minutos de variación). Se conserva en el VPS; no equivale a un respaldo externo. No hay purga automática de respaldos. Revisar retención y espacio con el responsable de operación.

## Evidencia

- 42 pruebas automatizadas aprobadas para la versión desplegada.
- 113 enlaces del centro de entrega comprobados.
- Paquetes transferidos al VPS y SHA-256 coincidente.
- API remota: 45 productos de Playa y 57 de Tulum, sin mezcla de sede.
- Cotización ficticia de Tulum: avocado toast $187 + empaque $20 = $207 MXN.
- Solicitud ficticia de licencia guardada; consulta por owner disponible.
- Descargas de los dos ZIP: visitante bloqueado; sesión owner autorizada y contenido con hash correcto.
- Credenciales, código backend e investigación no accesibles por rutas públicas.
- Respaldo ejecutado y restaurado en copia temporal: integrity_check correcto y conteos coincidentes.
- Informe observado en Chrome de escritorio; no se amplía la revisión visual a dispositivos no probados.

Los resultados técnicos se conservan en `registry/server-smoke.json`, `registry/server-backup-check.json`, `registry/public-verification.json` y `registry/https-private-verification.json`.

## Límites

Es una demostración publicada para revisión, no operación comercial. No hay cobros reales, pedidos enviados a cocina, mensajes a la marca ni automatización de redes. Usar datos ficticios. Aprobar condiciones operativas, privacidad, medios, idiomas y accesibilidad antes de activar usos comerciales.

La versión anterior en GitHub permanece como referencia de entrega; los cambios de publicación se incorporan a la misma rama del proyecto, sin merge a `main`.

## Comprobaciones HTTPS

Sitio, informe, menú, licencias y acceso del equipo respondieron HTTP 200 usando el dominio y validación TLS completa contra el VPS. Entregables y ZIP sin sesión: 401; código y credenciales por HTTP: 404. La verificación privada comprueba login, cookie Secure y descargas con hash coincidente sin extraer credenciales del servidor. La comprobación final sin fijar IP y la revisión en Chrome quedaron registradas; el resolver del sistema local conservó temporalmente la respuesta negativa anterior.

## Actualización de marca y reputación

Release visual `20261214-05`, con 37 comprobaciones HTTPS aprobadas. El release `20261214-06` incorpora esa evidencia a la entrega y conserva los mismos recursos del sitio. Datos de usuarios, pedidos y solicitudes preservados; catálogo 102 productos, dos sedes y 28 registros de medios. Veintiuna fotografías del catálogo de Playa son públicas; las cinco rotuladas como referenciales están solo en la biblioteca privada. No se cambiaron DNS, certificado ni configuración de otros proyectos. La revisión visual del nuevo diseño sigue pendiente por el fallo del servicio de navegador.
