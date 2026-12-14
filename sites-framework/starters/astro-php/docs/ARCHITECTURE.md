# Arquitectura

Configuración de proyecto → `configure.mjs` → configuración de sitio + defaults CMS → Astro → `dist/`.

Markdown y TypeScript son la fuente de rutas, colecciones, sitemap y datos estructurados. PHP opera sobre la salida: marcadores `data-cms`, contacto e imágenes. Las colecciones del CMS se exportan como JSON y vuelven a Markdown mediante un importador validado. Este diseño permite hosting compartido; no promete sincronización bidireccional automática.

`public/admin/bootstrap.php` inicia sesión y carga configuración local. `lib.php` contiene autenticación, CSRF y persistencia. `validation.php` define los contratos de restauración, contenido y ajustes. `state.php` exige token Bearer independiente; los formularios del panel exigen sesión. El almacenamiento se inicializa desde ejemplos y sus escrituras usan archivo temporal único y rename. No hay base de datos ni roles múltiples.

La extracción original usó una allowlist explícita de archivos fuente y SVG demo. `package-files.json` es el contrato distribuible final. El generador de proyectos vive en el framework padre; este starter no duplica copia de carpetas. Configuración activa, dependencias, builds, medios de clientes y datos locales permanecen fuera del paquete.

Los cambios de contactos se aplican como reemplazos del HTML construido. Configura los canales antes del primer build para que existan sus valores iniciales; después de cambiar `project.json`, vuelve a construir. Los cambios complejos de estructura deben hacerse en fuentes.

Las pruebas cubren límites de datos, rutas de escritura, autenticación, CSRF, exportación/restauración, rechazo de SVG y bloqueo local del estado. No simulan el correo del hosting ni equivalen a una auditoría de producción.
