# Diseño de la experiencia

## Dirección visual aplicada

La marca pública usa blanco, negro y una yema amarilla/naranja. La propuesta conserva esos rasgos y añade crema cálida, verde suave y tipografía editorial. La fotografía de fachada sitúa al visitante en Playa; no se presenta una foto de Playa como evidencia de Tulum. El huevo vectorial es una ilustración original de interfaz, no una foto de producto.

| Token | Valor | Uso |
|---|---|---|
| Fondo | #F7F3E8 | Lectura y descanso |
| Tinta | #242720 | Texto, navegación, acciones |
| Yema | #FFB331 | Acentos y llamadas principales |
| Terracota | #D95A26 | Énfasis editorial |
| Verde | #DCE4C8 | Ubicaciones, estados suaves |
| Blanco | #FFFDF8 | Tarjetas y formularios |
| Tipografía | Arial/Helvetica + Georgia | Disponible localmente, sin descarga de fuentes |

Portada: promesa → menú → ubicación → licencias → canales. Menú: sede antes de producto, categorías horizontales, búsqueda, precio y personalización. Licencias: proceso antes de formulario, con una explicación clara de qué sucede al guardar.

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
