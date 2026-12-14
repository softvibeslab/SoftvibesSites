# Starter Astro + CMS PHP

Sitio inmobiliario neutral con landing, catálogo filtrable, fichas, zonas, blog, contacto, enlaces y editor. La marca y el inventario son ficticios. Incluye únicamente ilustraciones SVG de demostración creadas para esta base; no requiere cuentas externas para compilar.

## Inicio

Requisitos: Node.js 22.12+ y npm; PHP 8.1+ con `fileinfo`, `json`, `mbstring`, `session` e `iconv` para CMS y pruebas HTTP. Se verificó con las versiones registradas en `tests/VERIFICATION.md`.

Desde el proyecto generado por la CLI del framework, entra a la carpeta de este starter (habitualmente `site/`):

```sh
npm ci
npm run configure -- --config ../project.json
npm test
npm run dev
```

`configure` consume `project.json` versión 1.0: marca, descripción, color, dominio, idioma de formato, moneda, modo demo, correo y WhatsApp. Acepta la extensión opcional `contact.calendar_url` HTTPS. Actualiza `src/config/site.generated.json`, los valores iniciales de contacto del CMS y `robots.txt`. Rechaza datos inválidos antes de escribir; no crea credenciales ni cambia contenido o datos del CMS en uso. Los teléfonos usan 8–15 dígitos internacionales sin signos. El dominio debe ser un origen HTTP(S), sin ruta ni credenciales. Ofertas, FAQ y hallazgos del contrato común no se importan automáticamente: el contenido editorial tiene el contrato descrito abajo.

La interfaz editorial y el copy de demostración están en español. `locale` configura números y metadatos, no traduce el sitio. Monedas disponibles: MXN, USD y EUR. Sin WhatsApp configurado, los enlaces conducen a contacto. `demo: true` añade `noindex, nofollow` y bloquea indexación en robots; no reemplaza autenticación ni convierte contenido privado en público.

## Personalizar

- Identidad: `project.json` y `npm run configure`; detalles del asesor/redes/navegación en `src/config/site.ts`.
- Landing: `src/config/landing.ts`; componentes y textos en `src/pages/`.
- Inventario: `src/content/propiedades/*.md`, validado por `src/content.config.ts`.
- Artículos: `src/content/blog/*.md`; zonas: `src/data/zonas.ts`.
- Medios: ilustraciones demo en `public/img/demo/`; sustituir únicamente por material autorizado.

Todo inventario demo conserva `demostracion: true`. No se incluyen testimonios. Confirmar datos comerciales y revisar el aviso de privacidad antes de publicar. El framework no transforma automáticamente una demostración en una oferta verificada.

## CMS local

Astro Dev/Preview no ejecuta PHP. Para una prueba funcional:

```sh
npm run build
cp public/admin/config.example.php dist/admin/config.local.php
php -r 'echo password_hash(readline("Contraseña nueva: "), PASSWORD_DEFAULT), PHP_EOL;'
php -r 'echo bin2hex(random_bytes(32)), PHP_EOL;'
```

En `dist/admin/config.local.php`, fija un usuario, el hash generado, un `state_token` independiente y el correo receptor. No guardes contraseña, hash real ni token en Git o en el ZIP. El CMS permanece sin acceso mientras no haya usuario y un hash válido. El token protege la API de estado; no habilita por sí mismo acceso al panel.

```sh
php -S 127.0.0.1:8080 -t dist scripts/dev-router.php
```

Abre `http://127.0.0.1:8080/admin/`. El router local bloquea configuración y almacenamiento, porque el servidor PHP integrado ignora `.htaccess`. No uses ese servidor como hosting público. No configures correo receptor durante pruebas que no deban enviar mensajes.

## Contrato editorial y fuente de verdad

El CMS permite editar copies `data-cms`, contacto e imágenes del HTML desplegado. También mantiene propiedades y blog como JSON. Esas colecciones requieren exportación e importación para reconstruir rutas, SEO y sitemap:

```sh
npm run import:cms -- /ruta/contenido.json
npm test
```

El importador admite el JSON de Contenido o un respaldo versión 1 con `content`. Valida todo antes de escribir: identificadores, tipos, números, fechas, imágenes locales y Markdown sin HTML crudo. No elimina Markdown ausente del export. Para retirar una ficha del sitio público, elimínala explícitamente del código fuente y recompila. `borrador` sólo existe para artículos; la papelera del CMS no borra una ruta publicada.

Las propiedades admiten `title`, `summary`, `price`, `currency`, `type`, `zone`, `location`, `area`, `bedrooms`, `bathrooms`, `image`, `featured`, `demo`, `status`, `features`, `payment`, `body`. El blog admite `title`, `description`, `date` (YYYY-MM-DD), `image`, `draft` y `body`. Consulta `public/admin/storage/content.example.json` para ejemplos completos.

Un build nuevo reemplaza las ediciones hechas sobre HTML. Conserva antes un respaldo JSON y las imágenes; importa contenido, recompila y usa «Reaplicar copies» y «Reaplicar ajustes». Los binarios de medios y `config.local.php` no forman parte del respaldo JSON. La restauración valida el documento completo antes de escribir, pero no es una transacción de base de datos: conserva un respaldo anterior y evita ediciones concurrentes.

## Publicación

Publicar requiere autorización explícita para el destino. `dist/` es la salida de despliegue, nunca el código fuente. Hosting recomendado para este starter: Apache/LiteSpeed con PHP 8.1+ y `.htaccess` activo. En Nginx deben traducirse las protecciones antes de publicar, especialmente bloqueo de `/admin/storage/`, configuración local, archivos ocultos y ejecución de scripts en `/img/`. HTTPS es obligatorio en producción; cookies Secure dependen de que PHP reciba `HTTPS` correctamente desde el proxy.

Configura el CMS sólo en destino. Comprueba permisos de escritura acotados a almacenamiento, medios y HTML que se editará. Valida el envío real del formulario en ese hosting: `mail()` depende del proveedor; una prueba local no acredita entrega. El formulario valida consentimiento, campos y honeypot; para tráfico público agrega protección de abuso y límites de tasa del servidor según volumen.

## Verificación y límites

`npm test` ejecuta pruebas del configurador/importador, parser PHP, auditoría de distribución, chequeo Astro/TypeScript, build, enlaces y pruebas HTTP PHP aisladas. `npm run lint:php:real` usa el intérprete real. Las pruebas HTTP usan directorio temporal, credenciales aleatorias, servidor loopback y no envían correo.

El CMS es para un editor de confianza y bajo volumen. La sesión caduca tras 30 minutos de inactividad y se invalida al cambiar el hash; login, logout y formularios usan CSRF. Las subidas aceptan raster por MIME y dimensiones, no SVG. Se requiere revisar despliegue y concurrencia para equipos con varios editores. La auditoría automática detecta un conjunto de patrones y archivos no permitidos, no demuestra por sí sola ausencia de toda información sensible.

Dependencias de terceros se instalan desde `package-lock.json` y conservan sus licencias. Este directorio no concede una licencia adicional sobre ellas. Ver las condiciones de la distribución del framework.
