# Verificación de la distribución

Entorno observado: Node.js 24.15.0, npm 11.12.1 y PHP CLI 8.5.10.

| Comprobación | Resultado observado |
|---|---|
| `node --test tests/tools.test.mjs` | 4 pruebas aprobadas: configuración, rechazo de entradas peligrosas, importación de export/respaldo y rechazo sin escrituras parciales. |
| `node scripts/audit-template.mjs` | 72 archivos permitidos; sin archivos inesperados ni patrones de credenciales/rutas personales detectados. |
| `node scripts/lint-php-real.mjs` | 15 archivos PHP con sintaxis válida mediante intérprete real. |
| Instalación limpia `npm ci --ignore-scripts --no-audit --no-fund` | Pendiente: el sandbox impidió escribir caché/logs de npm; la repetición con permisos quedó interrumpida antes de confirmar instalación. |
| `npm test` completo (Astro check/build, parser PHP, smoke y HTTP) | Pendiente de instalación completa; no se afirma aprobado. |

Para cerrar la verificación desde este directorio:

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm test
npm run lint:php:real
```

La prueba HTTP está implementada en `tests/php_http_test.py`: autenticación, CSRF, copies saneados, creación/exportación de contenido, rechazo de SVG, API de estado, restauración de respaldo, protección del almacenamiento y logout. Usa un build copiado a un temporal y credenciales aleatorias; su existencia no equivale a una ejecución aprobada.

No se publicó, desplegó ni envió correo. La entrega de correo y las reglas del hosting real requieren verificación en destino; los resultados locales no las acreditan.
