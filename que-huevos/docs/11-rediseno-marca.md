# Rediseño, fotografía y reputación

14 de diciembre de 2026 · Solicitud: acercar el sitio al branding y concepto de Qué Huevos, investigar opiniones y recuperar fotos de menú.

## Dirección aplicada

Logo original; negro, blanco y amarillo yema. Se añade verde palma, retícula suave de azulejo, composición de postal y fotografía de comida. El concepto expresa desayuno mexicano y norteamericano, café y una esquina relajada de Playa. Se conservan los recorridos de restaurante y licencias, ES/EN, menú por sede y demo transaccional.

La portada incorpora avocado toast, ubicación de Quinta con 48, fachada, horchata espresso, platos dulces, reseñas, canales oficiales y preguntas frecuentes. Los detalles de marca se extienden al menú, diálogos, licencias y controles compartidos. No se generan imágenes de comida ni se usan fotos de otro cliente.

## Investigación y decisiones

| Canal | Evidencia | Aplicación |
|---|---|---|
| Web oficial | Logo, ambiente, PDF, WhatsApp, Rappi, horarios y licencias | Fuente primaria de identidad y carta |
| Google | Ficha de Playa: 4.5/5, 1,785 opiniones; muestra visible de diez reseñas relevantes | Rating fechado y dos resúmenes atribuidos |
| Tripadvisor | 4.2/5, 136 opiniones; reseñas positivas y críticas | Un resumen atribuido; se excluye una reseña de Tulum mezclada en la ficha |
| Rappi Playa | 58 productos con imagen; 26 imágenes descargadas y examinadas | 21 fotos públicas; 17 productos vinculados, horchata y tres platos dulces |
| Wanderlog y Restaurant Guru | Contexto de ambiente y reputación | Contraste; sus conteos y teléfonos no sustituyen fuentes directas |
| Reddit | Fragmento de experiencia de viajero | Contexto secundario; no se publica como testimonio |
| Uber Eats | Búsquedas por nombre, ciudad y dominio | Sin ficha inequívoca verificada; no se inventa enlace |

Las valoraciones son una captura del día de consulta. La muestra no es exhaustiva ni estadísticamente representativa. Rappi mostró 4.9/5 con 194 valoraciones y productos no disponibles en esa sesión; esos datos dependen del contexto y no se publican como estado operativo permanente.

La evidencia completa está en `research/refresh-evidence.json`, `research/sources.json` y `research/raw/rappi-product-images.json`. Se recuperó el catálogo visible mediante una página pública guardada desde Chrome; solo se conservan datos públicos de productos e imágenes, no cookies ni datos de la cuenta del navegador.

## Fotografía y menú

Las fotos de enfrijoladas, burrito vegetariano, tacos entomatados, jugo de naranja y jugo verde que estaban rotuladas como imágenes referenciales se excluyen del directorio público. Quedan clasificadas en el Media Hub privado. No se elimina ninguna marca de agua.

Cada fotografía pública tiene ID, sede, dimensiones, origen y hash. La vinculación a productos se hace por ID, nunca por coincidencia de nombre entre sedes. Los cafés fotografiados calientes llevan esa indicación. Las imágenes pueden mostrar acompañamientos propios del canal de reparto; las leyendas explican esta diferencia. No se cambian importes, empaque ni variantes a partir de fotos o promociones de Rappi.

Los medios se usan para la demostración de marca solicitada. La publicación en un canal público no acredita licencia comercial independiente: la validación de derechos permanece pendiente en el registro, sin marcarla artificialmente como aprobada.

## Opiniones

Se presentan tres resúmenes editoriales, sin comillas ni estrellas individuales inventadas: Ellen McKeever (burrito y atención), ManxMannReview (visitas repetidas y chilaquiles) y Raphael van Bürck (pan francés, smoothie, atención y precio elevado). Cada tarjeta incluye nombre público, plataforma, enlace y referencia temporal. Las fechas relativas de Google no se convierten en fechas exactas.

También se observaron críticas de servicio, esperas, precio y consistencia. El diseño incorpora precios visibles, cartas por sede, diferencias entre canales y preguntas frecuentes. Estas mejoras de información no se presentan como solución ya ejecutada de problemas operativos. Conviene revisar recepción de mesas, sustituciones, calidad de producto y respuestas a reseñas con el equipo.

## Actualización y aceptación

`app/config/brand-refresh.json` es el registro canónico de fotos públicas, reseñas, valoraciones y enlaces. Ejecutar `python3 scripts/build_brand.py` después de editarlo. Los estilos están en `app/public/assets/tropical.css`; la composición en `brand-sections.js`. Los cambios no requieren reemplazar pedidos, usuarios, leads ni publicaciones del CMS.

`node app/tests/test_brand.mjs` comprueba aislamiento por sede, búsqueda con acentos, filtro visual, exclusión de imágenes referenciales, conservación de precios, escape del título CMS y render ES/EN. El verificador del proyecto comprueba archivos, hashes y correspondencia de productos. La suite Python conserva los contratos de pedidos, roles, CMS y rutas privadas.

La revisión visual y el estado de publicación se registran en QA y en la evidencia de esta versión. No se afirma una auditoría completa de accesibilidad, permisos comerciales ni funcionamiento real de las plataformas externas.
