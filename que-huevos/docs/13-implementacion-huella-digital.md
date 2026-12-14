# Aplicación de la investigación al sitio

14-dic-2026 · Revisión de la web existente, sin crear un cliente ni una landing independiente.

## Diseño y alcance

La fotografía del espacio acompaña a la de comida. Portada: seis vistas seleccionadas y tres menciones editoriales. /experiencia/: nueve vistas filtrables, relato del espacio, fuentes y acceso a menú/ubicaciones. /sucursales/ y /links/: fotografía, mapa, carta y canales por sede. /licencias/: contexto visual y enlace oficial antes del formulario de prueba.

Se conserva amarillo yema, verde palma, crema, negro, logo oficial y tipografía del rediseño previo. Las imágenes cuadradas del perfil social se usan en módulos de tamaño razonable; la ampliación respeta proporción e imagen completa. El archivo arquitectónico lleva una etiqueta visible. Las imágenes originales no se editaron.

## Contrato de datos

place-content.json separa fotos de establecimiento de brand-refresh.json, que mantiene fotos de productos. Cada vista tiene ID estable, sede, archivo, dimensiones, fuente, crédito, URL, texto ES/EN, fecha contextual y bandera de archivo. No admite asignar una vista de Tulum a una tarjeta de Playa.

build_places.py valida sede, inspección previa y hash de las ocho candidatas antes de copiar originales al directorio público y Media Hub. Genera place-data.js y mantiene nueve vistas en la galería. La repetición no duplica registros del manifiesto. Una foto sin producto no debe resolverse como imagen de un producto nulo.

La colección de investigación conserva 22 fichas y un índice CSV/JSON. Varias fichas comparten URL; la cifra de fichas no se interpreta como voces independientes. Los originales descargados y las capturas de trabajo no se sirven desde la raíz del proyecto.

## Interacción y accesibilidad

Galería con botones semánticos, nombre accesible, sede y origen. El diálogo nativo soporta Escape, anterior/siguiente y flechas; conserva el foco en los controles y lo devuelve al botón de apertura al cerrarse. Las imágenes usan dimensiones explícitas y carga diferida. Respeta preferencia de movimiento reducido.

Los filtros de sede de galería no cambian el carrito. El selector de sede del menú espera una respuesta válida antes de sustituir datos, carrito y URL. Un fallo de red mantiene la selección anterior; los clics superpuestos no ejecutan dos cambios. La URL conserva otros parámetros y fragmento. El filtro de categoría conserva el botón y actualiza solo resultados.

Los títulos de página, banner demo y nombres accesibles se ajustan al idioma. La aplicación mantiene noindex y sus controles de acceso. No hay widgets sociales que carguen rastreadores al navegar; los enlaces se abren por decisión del visitante.

## Criterios de aceptación

- Nueve vistas, ocho Playa y una Tulum; tres del archivo 2018.
- Seis vistas en portada, todas con pie de fuente y enlace.
- Tulum enlaza a Rappi 1930419602 y @quehuevos_tulum; no recibe WhatsApp de Playa.
- Los 102 productos, precios base y 17 asociaciones fotográficas de menú se conservan.
- El filtro de galería no altera productos o carrito.
- Cambio de sede fallido no borra carrito ni cambia URL; cambio correcto persiste la sede.
- Diálogo con alternativa de cierre visible, Escape y navegación de teclado.
- ZIP sin bases de datos, credenciales o archivos de entorno; arranque limpio con 36 medios.
- Investigación y galería no exponen datos privados de operación.

## Verificación

Pruebas: app/tests/test_brand.mjs, app/tests/test_places.mjs y suite Python del piloto. Validaciones documentales: scripts/check_project.py; paquete portable: scripts/package.py. Los resultados exactos se registran en registry/digital-footprint-verification.json y release/digital-footprint-https.json.

La revisión visual en navegador del diseño renderizado permanece pendiente por el fallo del servicio CUA ya registrado. Los archivos seleccionados sí se inspeccionaron visualmente. Las pruebas de código y HTTP no se presentan como revisión completa de accesibilidad, diseño responsive o experiencia presencial.

## Operación

La actualización usa el despliegue versionado existente, conserva datos persistentes y permite volver a la versión anterior. No elimina releases anteriores porque el Media Hub existente puede conservar rutas absolutas. No cambia DNS, cuentas sociales, canales de compra ni datos comerciales externos.

El consentimiento y la captura de licencias siguen en modo demostración. Los rangos de presupuesto no se presentan como precios. Las nuevas fuentes no verifican ROI, territorio o soporte contractual.
