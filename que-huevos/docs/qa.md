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

## Actualización de marca del 14-dic-2026

- 42 pruebas Python aprobadas (16.107 s), ejecutadas con permisos de loopback. El primer intento en sandbox bloqueó seis pruebas HTTP al abrir puertos; al permitir loopback pasaron todas.
- Comprobaciones Node aprobadas: aislamiento de fotos por sede, 17 correspondencias, exclusión de cinco imágenes referenciales, búsqueda por acentos/idioma, filtro visual, conservación de precios y render ES/EN con título CMS escapado.
- HTML de portada ES/EN comprobado: etiquetas equilibradas. Manifiestos, archivos y hashes: correctos. 113 enlaces internos del centro de entrega comprobados.
- Las 26 imágenes se inspeccionaron visualmente; 21 se incorporan y cinco rotuladas como referenciales quedan fuera de la web.
- Fuentes oficiales, Google y Rappi se observaron directamente en Chrome. **La revisión visual del rediseño renderizado quedó bloqueada por fallos del servicio de navegador** (`browser access host unavailable` y continuación expirada). No se atribuyen al rediseño las pruebas visuales de la versión anterior.
- Se implementaron reglas responsive hasta 320 px y reduced-motion; queda pendiente comprobar visualmente esos tamaños, teclado y lectores de pantalla con el nuevo diseño. No hay medición Lighthouse/Core Web Vitals de esta versión.

Las verificaciones de publicación y HTTP de esta actualización se registran en `registry/brand-refresh-verification.json`.

La actualización respondió correctamente en 37 comprobaciones HTTPS: rutas públicas, recursos y hashes de las 21 fotos, catálogos 45/57, documentación privada denegada sin sesión y fuentes internas inaccesibles. Se conservaron los datos de ejecución; integridad SQLite correcta. Evidencia: `registry/brand-refresh-https.json`.
