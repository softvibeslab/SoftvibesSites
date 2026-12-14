# Arquitectura aplicada al piloto

Una instancia de negocio, dos sedes documentales y dos recorridos comerciales. **Sucursal no equivale a tenant**: el piloto no certifica aislamiento entre agencias o entidades jurídicas independientes. El código puede configurarse por marca, pero todavía no constituye un producto SaaS.

## Capas

```text
Fuentes públicas → facts / menú documental / decisiones
                              ↓
Marca y seed → HTML/CSS/JS → API Python → SQLite privada
                  ↓             ↓             ↓
           Restaurante     Leads licencias    CMS / bitácora
                  ↓             ↓             ↓
                Evidencia QA + centro de entrega + ZIP
```

Sin dependencias de runtime externas: Python estándar, SQLite y navegador. `scripts/generate_qr.py` utiliza qrcode ya disponible en el entorno de construcción; los SVG generados viajan en el ZIP y no son requisito para iniciar la app.

## Reutilización técnica

Adaptación selectiva de cinco módulos backend y su suite de Chez Waffle. Se neutralizaron nombres, cookies, variables, archivos de BD, folios, dominios de prueba y referencias a sucursales. Los IDs permitidos se cargan del seed; una prueba demuestra que otra sede arbitraria funciona. La estructura de entrega y contratos procede del blueprint general; no se copiaron ventas, usuarios, medios ni textos de clientes.

La interfaz pública y el espacio de equipo son nuevos para Qué Huevos. El módulo B2B de licencias, sus estados, consentimiento y métricas locales se implementaron específicamente. Los cambios de código tienen procedencia técnica en [procedencia-codigo.json](procedencia-codigo.json).

## Persistencia y reglas

- `branches`, `products`, `offers`: catálogo y versiones por sede, precios enteros en centavos. 102 fichas curadas; catálogo completo sigue en los PDF.
- `quotes`, `orders`, `payments`, `refunds`, `timeline`: cotización del servidor, reserva transaccional e idempotencia. Fulfillment separado de pago.
- `users`, `sessions`, `attempts`: roles, alcance por sede, hashes de contraseña, tokens de sesión hasheados, límites de acceso.
- `cms`, `content_versions`, `media`, `briefs`: borrador/revisión/publicación, conflicto de versión y evidencia de derechos.
- `ledger`, `surveys`: puntos y encuesta por pedido; reglas propuestas, no campaña comercial activa.
- `license_leads`: contactos B2B privados con consentimiento y versión; solo owner puede consultar y actualizar.
- `events`, `audit`: eventos de interacción sin PII y bitácora del equipo. Son conteos de prueba, no atribución externa.

La base inicial está vacía de ventas/leads. Las cuentas demo se generan localmente con contraseñas aleatorias en un archivo privado 0600. No se usan credenciales predeterminadas publicadas. Seed y documentación están fuera de app/public. La raíz no debe servirse con un servidor de archivos genérico.

## Interfaces

`GET /api/v1/session` establece sesión y CSRF. `GET /bootstrap` devuelve catálogo/contenido de la sede. Las mutaciones llevan JSON y `X-CSRF-Token`; la aplicación valida Origin cuando se envía. Cotizaciones no admiten importes del cliente. El backend calcula empaque y modificadores. La misma clave de pedido no crea otra orden; un cuerpo diferente devuelve conflicto.

`POST /license-leads` requiere consentimiento, clave idempotente y perfil de proyecto. Guarda localmente; no envía nada. `GET/PATCH /admin/license-leads` exige owner; `expected_version` evita pisar un seguimiento paralelo. `POST /events` solo admite nombre/sede/canal de una lista cerrada. `GET /admin/funnels` expone agregados a owner.

El adaptador Stripe heredado conserva pruebas de firma, moneda, importe, cuenta, duplicados y reembolsos; no se configuraron claves ni webhooks externos. Una sola cuenta operadora por instancia no sirve para liquidar franquicias o licenciatarios independientes. La activación multioperador requeriría un proyecto separado.

## Límites y evolución

SQLite/HTTP stdlib permiten revisión y piloto de una instancia. Antes de carga pública: proxy HTTPS, límites de conexión, backups probados, alertas, retención, recuperación de acceso y evaluación de concurrencia. No se realizó prueba de carga ni pentest. Para SaaS: control de tenants/agencias, PostgreSQL/RLS o aislamiento equivalente, almacenamiento de objetos, colas y pruebas de separación explícitas. Los requisitos Agency/Cloud del blueprint siguen propuestos, no activos.

No hay POS, impresora, facturación, reservas de mesa, cobro dividido, mapa real de reparto, mensajería ni publicación social automática. La API ofrece más operaciones que las pantallas simplificadas del piloto; la matriz de entrega distingue ambos niveles.
