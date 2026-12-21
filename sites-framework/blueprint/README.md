# Softvibes White Label — análisis y plan maestro

Fecha: 14 de diciembre de 2026 · America/Cancun. Estado: **propuesta de producto y especificaciones; no implementación nueva**. Originalmente preparado como documento interno bajo `private/`. Esta copia portable se incluye en el repositorio por solicitud expresa del usuario el 14 de diciembre de 2026; no concede acceso a datos de ejecución ni a cuentas de clientes.

## Decisión recomendada

Evolucionar **Sites Framework** hacia una fábrica de soluciones digitales con tres productos sobre contratos comunes:

1. **Factory:** Softvibes produce análisis, estrategia, diseño, sitios, contenido, aplicaciones, documentación y entrega para sus clientes.
2. **Agency:** otras agencias usan esos procesos, plantillas y aplicaciones bajo su marca, con sus propios clientes, cuentas y condiciones comerciales.
3. **Cloud:** los negocios contratan una aplicación por suscripción; cada organización puede tener sucursales, usuarios y módulos.

El usuario confirmó que desea las tres vías. Construirlas en secuencia reduce retrabajo: primero estandarizar lo que se entrega, luego quién lo distribuye y finalmente cómo se opera como servicio compartido. La primera vertical recomendada es **gastronomía**, con presets para cervecería/taproom y restaurante/brunch multisucursal. Las demás verticales reutilizan el núcleo y mantienen sus propios contratos de negocio.

## Lo que ya existe

| Base | Aporte comprobado en esta revisión | Límite |
|---|---|---|
| `sites-framework/` | 13 skills, workflows, starters (incluido gastronomy), CLI, esquemas, exportación y empaquetado | Sus siete módulos opcionales son recetas; no son aplicaciones conectadas |
| Cisne Negro | CMS editorial, publicación, medios privados/públicos, pedidos de mesa, cuentas, cobros, cortes y Pasaporte | Aplicación de una marca; código e identidad acoplados; distintas generaciones en el árbol |
| Chez Waffle | Pedidos multisucursal, precios en servidor, roles, stock/cupos, pagos, reembolsos, puntos, encuestas y 33 familias de entrega | Demostración; una instancia/una entidad receptora de pagos; no SaaS multitenant |
| MenuVibes | Referencia existente de negocio/tenant, branding, Supabase Auth y esquema RLS | Revisión documental y de esquema; no se probó su servicio remoto ni se propone sustituirlo |
| Hermes Sites Specialist | Selección, contexto, handoff y workflows de agencia | Debe converger con las reglas actuales del framework y del workspace |
| Kit Chamba y productos empaquetados | Separación entre producto, ejemplos, material de venta y distribución | No constituyen por sí solos una plataforma de operación o suscripciones |

## Qué contiene este paquete

| Documento | Para qué sirve |
|---|---|
| [01 — Diagnóstico](01-diagnostico.md) | Evidencia, diferencias entre proyectos, riesgos y decisiones de extracción |
| [02 — Arquitectura](02-arquitectura.md) | Factory, Agency, Cloud; módulos, datos, aislamiento y actualizaciones |
| [03 — Diseño de producto](03-diseno.md) | Experiencias por rol, navegación, tokens, estados y criterios de UX |
| [04 — Skills, herramientas y workflows](04-ecosistema.md) | Qué conservar, qué ampliar y cómo ejecutar el proceso |
| [05 — Roadmap y negocio](05-roadmap.md) | Fases, esfuerzo, responsables, hitos, paquetes y medición |
| [SPECS](specs/README.md) | Requisitos implementables con criterios de aceptación |
| [Matriz de 33 familias](inventario/entregables.csv) | Entregable → módulo → valor → prioridad → verificación |
| [Inventario del workspace](inventario/workspace.csv) | Cobertura de carpetas, clasificación y evidencia de revisión |
| [Catálogo local de skills](inventario/skills.csv) | Metadatos de skills locales; no concede derechos de redistribución |
| [Herramientas disponibles](inventario/tools.json) | Superficies detectadas en esta sesión; disponibilidad no equivale a conexión |
| [Contratos de ejemplo](contratos/README.md) | Ejemplos ficticios de proyecto, módulo, artefacto y workflow propuestos |
| [06 — Verificación](06-verificacion.md) | Pruebas ejecutadas, alcance y limitaciones |

## Orden de construcción

| Hito | Resultado verificable | Estimación de calendario* |
|---|---|---|
| A. Contratos y extracción | Inventario vigente, 33 familias normalizadas, ejemplos ficticios y fuentes canónicas | Semanas 1–2 |
| B. Factory operativa | Un brief genera un paquete coherente y verificable de entregables | Semanas 3–5 |
| C. Runtime gastronómico | Instancia independiente por negocio; sitio, CMS y pedidos con módulos elegibles | Semanas 6–9 |
| D. Agency | Otra agencia instala, cambia su marca y entrega dos clientes sin apoyo del autor | Semanas 10–12 |
| E. Cloud beta | Alta, aislamiento, dominios, suscripción y operación de tenants en plataforma | Semanas 13–18 |
| F. Piloto y estabilización | Restauración, actualización, soporte, conciliación y medición verificadas | Semanas 19–22 |

*Estimación de planificación, no compromiso: equipo técnico de dos personas con dedicación completa, diseño/QA parcial y decisiones de producto disponibles. Detalle, rango de esfuerzo y dependencias en el roadmap. Con una sola persona el calendario se amplía; disponer de agentes no elimina revisión, integración ni validación externa.*

## Criterio de éxito

Un operador distinto del creador puede elegir un preset, aportar datos autorizados y generar una entrega con su propia marca. Cada archivo declara origen, versión, audiencia y estado. Un segundo cliente no hereda contenido, permisos ni conexiones del primero. La misma versión del producto puede actualizarse sin sobrescribir contenido editorial u operaciones. En Cloud, esos límites se comprueban también en API, base de datos, archivos, búsqueda, jobs, cachés y exportaciones.

Se ejecutaron **89 pruebas aprobadas** sobre el núcleo y flujos seleccionados de ambos proyectos. Esto acredita esas pruebas locales, no producción, pagos reales, capacidad SaaS ni una auditoría de seguridad completa. El verificador documental del framework detectó una referencia faltante a `docs/VALIDATION.md`.

## Primer sprint concreto

Crear los contratos `agency`, `project`, `module`, `artifact`, `workflow` y `release`; extender el registro de módulos con dependencias; incorporar las 33 familias al generador; generar dos paquetes ficticios de gastronomía y uno de otra vertical con el mismo código. Conservar el renderer y la CLI actuales donde sirvan. No migrar clientes reales para demostrar la fábrica.

No se modificó código de clientes ni se publicó, desplegó, cobró, envió mensajes o instaló un perfil. El paquete es material interno de decisión; para distribuirlo a agencias deberá producirse una edición neutral sin este diagnóstico de clientes.
