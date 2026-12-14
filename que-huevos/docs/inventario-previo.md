# Inventario previo y elección de base

2026-12-14 · Workspace SoftvibesSites. [81 entradas agrupadas](inventario-previo.csv), actualizadas desde inventarios de 8 y 14 de diciembre. Se revalidaron rutas y fuentes breves; no se auditó funcionalmente cada sitio. Archivos, herramientas externas y colecciones no cuentan como landings del nicho. Las variantes se agrupan; la raíz contiene ahora el nuevo proyecto. No se abrieron secretos ni bases de clientes.

## Encargo
Restaurante de desayunos/brunch en Riviera Maya con menú por sede, visita/pedido y captación separada para licencias de uso de marca. Ambas prioridades confirmadas por el usuario.

## Comparación y decisión

| Candidato | Encaje | Decisión |
|---|---|---|
| Chez Waffle, app/ | Mismo nicho; desayunos, ES/EN, catálogo, pedidos, CMS, roles | Base principal: adaptar 5 archivos backend, pruebas y estructura de recorridos. Código transaccional ya probado; frontend nuevo para la marca. |
| Cisne Negro, hosting-independiente/ | Relacionado: cervecería y operación de mesas | Reutilizar metodología y contratos de entregables. No fusionar sus bases ni añadir su operación de mesas sin adaptación. |
| Malandra | Relacionado: cervecería, Astro/PHP CMS | Adecuado para landing editorial; menor cobertura del pedido transaccional. |
| Atelier Noisette | Relacionado: repostería por encargo | Referencia de catálogo/consulta; subnicho y conversión distintos. |
| Caimán Tugurio | Relacionado: consulta de menú | Útil para navegación; sin equivalente operativo acreditado. |
| MenuVibes | Relacionado: producto B2B de menús | Referencia futura para SaaS; no mezclar un producto multitenant con esta instancia. |

Nicho existente: no corresponde comprar ni investigar una plantilla nueva en Envato. Se leyeron README y backend del candidato; no hay AGENTS/CLAUDE/package.json aplicables en app. Estado Git previo: chez-waffle y que-huevos sin seguimiento en repo raíz; index.html ya modificado. Ningún cambio en el cliente fuente.

## Reutilización autorizada
Únicamente código seleccionado, pruebas saneadas, estructura de conversión y familias de artefactos. No se transfieren fotografías, catálogo, usuarios, pedidos, métricas, dominios, identificadores o credenciales. Se registra hash de origen técnico en docs/procedencia-codigo.json. La capa de marca se define en seed.json; datos operativos privados en .local.
