# QA y límites de la entrega

Fecha: 14 de diciembre de 2026 · America/Cancun. Entorno local, Python/SQLite y datos ficticios. La aceptación del piloto y la autorización para producción son hitos diferentes.

## Verificación automatizada

**Resultado final: 42 pruebas aprobadas en 16.435 segundos.** Sintaxis de los tres módulos JavaScript verificada con `node --check`.

Comando reproducible: `python3 -m unittest discover -s app/tests -v`.

La suite cubre transacciones, precios, variantes, capacidad, concurrencia e idempotencia de pedidos; cobros/reembolsos simulados; permisos, sesiones, CSRF y separación de sucursales; publicaciones CMS y conflictos de versión; medios, rutas privadas, Club y encuestas. Las pruebas específicas verifican captación B2B, consentimiento, límite de solicitudes, estados y versiones, eventos permitidos, ausencia de ventas iniciales, configuración de sucursales, empaque y elección de platillo.

La verificación HTTP usa servidores temporales en loopback. Comprueba que PDF/XLSX privados requieren una sesión de equipo y que código, investigación y credenciales no se sirven. La prueba de respaldo restaura una solicitud ficticia, conserva permisos privados y rechaza destinos dentro del directorio de origen.

`scripts/check_project.py` valida 102 productos, dos sedes, 13 fuentes, diez SPECS, 33 familias, 16 piezas editoriales, tres PDF, hashes de imágenes y enlaces del centro de entrega. `scripts/package.py` comprueba CRC, hashes por archivo y arranque desde una extracción limpia: dos sedes, 102 productos, dos medios y cero pedidos/solicitudes.

Los resultados finales y el hash del ZIP quedan en `release/verification.json`. Los logs de desarrollo pueden quedar en `/tmp`; no se incluyen en el paquete.

## Revisión visual y recorridos observados

- Chrome de escritorio: portada, menú y cambio de sede. Tulum mostró sus 57 productos, sin mezclar precios de Playa.
- Pedido ficticio: avocado toast de Tulum $187 + empaque demo $20 = $207 MXN. Cotización, aceptación de condiciones demo, creación y seguimiento visibles. Sin cobro ni envío externo.
- Licencias: formulario con identidad ficticia, consentimiento obligatorio y marketing independiente. Guardado local con folio visible y controles deshabilitados para evitar repetición accidental.
- Emulación móvil: portada a 390 × 900 y sección del formulario a 375 × 667 observadas. Contenido en una columna y controles visibles. No equivale a una auditoría completa de todos los recorridos y dispositivos.
- PDF: primera página de la presentación ejecutiva rasterizada y revisada; los tres archivos contienen texto seleccionable. Revisión editorial y visual exhaustiva pendiente de aceptación del negocio.

## Pendientes explícitos

Completar teclado, lectores de pantalla, contraste sistemático, traducción integral, variantes del menú completo, pruebas a 360/768/1440 y dispositivos físicos. No se midieron Lighthouse, Core Web Vitals ni capacidad de carga comercial. No se realizó pentest ni auditoría legal.

Extracción social parcial; WhatsApp no expuso el inventario del catálogo. El vídeo de YouTube se identificó mediante metadatos y descripción, sin análisis audiovisual completo. No hay ventas históricas, Insights privados ni resultados de campañas que permitan prometer ROI.

Pagos externos, correo/WhatsApp, publicaciones, delivery propio y plataforma Agency/SaaS requieren verificaciones posteriores. El servidor stdlib es el runtime del piloto local, no una recomendación de despliegue público directo.

## Aceptación del negocio

Revisar los recorridos, resolver [el cuestionario](../entregables/cuestionario-validacion.md), registrar decisiones y elegir alcance según [el plan](03-plan.md). Entregar el ZIP no publica ni habilita transacciones reales.

## Preparación para publicación

La suite incorpora el informe público y la protección de ZIP frente a visitantes y cuentas cliente. QR regenerados para https://quehuevos.softvibes.art. Despliegue y DNS se registran por separado en docs/10-despliegue.md; no se confunde el estado local con disponibilidad pública.
