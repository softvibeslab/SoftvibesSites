# Diseño de la experiencia

## Dirección visual aplicada

Se usa el logotipo original con sus bloques negros, letras blancas y yemas amarillas. La extensión tropical toma el verde de las palmas, la palapa y la retícula de azulejo del local. La tipografía de titulares es gruesa y condensada; se elimina la cursiva editorial como rasgo principal. No se atribuye esta propuesta a un manual corporativo recibido.

| Token | Valor | Uso |
|---|---|---|
| Crema | #FAF6EA | Fondo y lectura |
| Tinta | #171C18 | Texto, logo y contraste |
| Yema | #FFBD38 | CTA y pedidos oficiales |
| Palma | #234D39 | Ambiente, titulares y superficies |
| Acento | #A5411B | Detalles y foco |
| Verde claro | #DFE9CC | Estados y fondos suaves |
| Blanco cálido | #FFFDF6 | Tarjetas |
| Tipografía | Impact / Arial Black + Arial | Titulares contundentes y lectura sin descargas externas |

Portada: antojo y ubicación → reputación fechada → tres platos por sede → ambiente de Playa y platos dulces → reseñas atribuidas → pedidos oficiales → sedes → licencias → FAQ. Las fotos del catálogo de Rappi Playa se identifican como tales; cinco imágenes marcadas como referenciales se excluyen. 17 productos tienen fotografía vinculada por ID y sede, sin reemplazar el precio del PDF.

Menú: sede antes de producto, categorías, búsqueda sin sensibilidad a acentos, filtro «con foto», imagen o alternativa neutral, precio y personalización. Tulum conserva su carta sin fotos prestadas de Playa. Carrito y solicitudes siguen en demostración; Rappi y WhatsApp son enlaces externos de compra real.

Más detalle y trazabilidad: [Rediseño y reputación](11-rediseno-marca.md).

## Mapa de rutas

| Ruta | Audiencia | Acción |
|---|---|---|
| / | Comensal y visitante | Explorar menú / encontrar sede |
| /menu/?branch=playa o tulum | Comensal | Buscar y seleccionar; consultar PDF oficial |
| /sucursales/ | Visitante | Abrir indicaciones de la sede |
| /pedir/ | Usuario de prueba | Cotizar y crear recogida demo |
| /pedido/?token=… | Creador del pedido | Seguimiento sin exponer contacto completo |
| /licencias/ | Interesado B2B | Guardar solicitud de prueba |
| /club/ y /opina/ | Cliente de prueba | Puntos e información de experiencia |
| /links/ | Audiencia de redes | Acceder a canales oficiales |
| /admin/ | Equipo autenticado | Operación, catálogo, leads y medición |
| /cms/ | Owner/manager/editor | Borrador → revisión → publicación local |
| /entrega/, /analisis/, /media-hub/ | Equipo editorial | Consultar documentación protegida |

## Flujo restaurante

Sede → menú → opciones requeridas → selección → horario de recogida → cotización del servidor → consentimiento de demo → pedido idempotente → pago/efectivo de prueba → preparación → recogida → encuesta. Un enlace externo a Rappi o WhatsApp se mide como clic, no como venta.

El cambio de sede vacía la selección para impedir pedidos con productos de otra carta. Las opciones frío/caliente y salsa son explícitas. Los impuestos no se infieren del PDF. El pickup no supone cobertura de reparto. La entrega propia está desactivada por falta de CP, tarifas y responsabilidades verificadas.

## Flujo licencias

Conocer modelo → entender etapas → ciudad/experiencia/horizonte/capital opcional → consentimiento específico → guardado local → revisión por owner. Estados: new → reviewing → qualified → meeting → closed, con reapertura controlada. Los estados describen seguimiento, no decisiones jurídicas ni compromisos comerciales.

El gerente de una sucursal no recibe automáticamente acceso a oportunidades de expansión. La persona solicitante no queda inscrita por defecto en marketing. No se muestran ROI, plazo de recuperación, regalías o territorios inventados.

## Adaptación y accesibilidad

Diseño responsive previsto para 360, 390, 768 y 1440 px; tarjetas y formularios pasan a una columna cuando corresponde. Controles nativos, etiquetas visibles, enlace de salto, foco visible, mensajes de estado, diálogo con cierre y navegación por teclado. Los estados no dependen solo de color. Animación mínima con preferencia de movimiento reducido.

Las pruebas de código y HTTP no sustituyen la comprobación visual en navegador. La evidencia real de revisión y sus límites se registra en [qa.md](qa.md). El modo demo mantiene noindex; el SEO comercial requiere dominio y datos aprobados antes de activar canonical, sitemap y datos estructurados.

## Sistema de componentes

Cabecera y pie comunes; selector de sede; tarjeta de producto; grupo de modificadores; resumen/cotización; ficha de ubicación; formulario B2B; tabla de operación; tarjeta KPI; editor de contenido; biblioteca; tarjeta documental. Código de interfaz en app/public/assets, datos en app/config/seed.json, contenido editable versionado en SQLite.

No hay pagos ni integraciones externas dentro del diseño del piloto. Las advertencias visibles se limitan al carácter de demostración y a las decisiones que sí necesita tomar la persona usuaria.
