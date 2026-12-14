# Pruebas

- `npm test`: herramientas Node, parser PHP, allowlist, Astro check/build, rutas y pruebas HTTP PHP.
- `npm run lint:php:real`: lint con el PHP instalado; falla si no existe.
- `npm run test:php`: requiere un build previo, copia la salida a un temporal y prueba allí, con credenciales nuevas por ejecución.

Las pruebas HTTP usan localhost y puerto efímero. Si PHP no está instalado se reporta skip explícito; no se considera verificado el runtime. Para una entrega con CMS se requieren pruebas PHP reales. No prueban envío de correo ni configuración Apache/Nginx.
