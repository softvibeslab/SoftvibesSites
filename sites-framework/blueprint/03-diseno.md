# Diseño de producto y experiencias

Especificación de UX propuesta; no se generó un nuevo sitio ni se realizó una revisión visual completa de los sitios actuales en navegador.

## Cuatro superficies

| Superficie | Usuario y objetivo | Navegación principal |
|---|---|---|
| Factory Studio | Operador de agencia produce una entrega | Proyectos, Fuentes, Diseño, Artefactos, Workflows, QA |
| Portal de entrega | Cliente revisa y acepta lo recibido | Resumen, Sitio, Análisis, Plan, Contenido, Manual, Pendientes |
| Business Console | Dueño/equipo opera el negocio | Hoy, Pedidos, Catálogo, Sucursales, Club, Encuestas, CMS |
| Agency / Platform Console | Agencia o plataforma administra servicio | Clientes, Marcas, Instalaciones, Planes, Uso, Soporte |

La persona no necesita conocer el modelo de IA, scripts o proveedor de despliegue para revisar una propuesta o atender un pedido. Esos detalles pertenecen al panel técnico y al anexo de entrega.

## Recorrido de un proyecto

```mermaid
flowchart LR
    B[Brief] --> I[Inventario y preset]
    I --> E[Fuentes y pendientes]
    E --> O[Oferta y alcance]
    O --> D[Dirección visual]
    D --> P[Preview de entregables]
    P --> Q[QA y revisión]
    Q --> H[Entrega y aceptación]
    H --> M[Medición y mantenimiento]
```

El onboarding solicita objetivo, organización, sedes, oferta, conversión, contacto confirmado, activos disponibles y módulos deseados. Importar investigación propone datos con fuente; el responsable resuelve contradicciones. Un dato desconocido se conserva como pendiente y bloquea solo los entregables que dependan de él.

## Pantalla central de proyecto

```text
┌ Agencia / Cliente / Proyecto ── Entorno: DEMO ── Versión ───────────┐
│ Resumen | Fuentes | Sitio | Contenido | Entrega | QA | Historial    │
├──────────────────────────┬───────────────────────────────────────┤
│ Próxima acción           │ Preview del artefacto seleccionado    │
│ 2 datos por confirmar    │ Escritorio / Celular / Imprimir        │
│ 6 entregables listos     │                                       │
│                          │ Fuente y fecha / Estado / Responsable │
│ Checklist del hito       │ Cambios respecto de versión anterior │
├──────────────────────────┴───────────────────────────────────────┤
│ Guardar borrador         Solicitar revisión          Generar      │
└──────────────────────────────────────────────────────────────────┘
```

Cambiar de cliente requiere contexto visible persistente. Generar y publicar son acciones distintas. Un error de generación conserva la última versión aceptada; la UI muestra qué paso falló y si repetirlo puede tener coste.

## Sistema visual white label

Separar tres niveles de tokens: **producto** (layout, espaciado, semántica), **agencia** (logo y marca del proveedor en portal/documentos) y **negocio** (sitio/menú/comunicación al consumidor). Precedencia explícita; una marca de agencia no debe sustituir accidentalmente el nombre del restaurante en un recibo.

| Grupo | Tokens/propiedades |
|---|---|
| Identidad | nombre, logo claro/oscuro, favicon, firma, terminología del club |
| Color | surface, text, muted, primary, on-primary, accent, success, warning, danger, focus |
| Tipografía | familias licenciadas, escala, pesos, altura de línea y ancho de lectura |
| Geometría | espaciados, radios, bordes, grid, ancho máximo, densidad operativa |
| Movimiento | none/subtle/expressive, duración y alternativa reduced-motion |
| Contenido | tono, tratamiento, glosario, idiomas y convenciones locales |

Presets visuales orientativos: taproom nocturno con alto contraste y acentos; brunch cálido y luminoso con fotografía; servicios editorial y sobrio. Son direcciones de diseño nuevas, no copias de colores, personajes o fotografías de los clientes fuente. Una agencia puede suministrar otro tema que supere las comprobaciones.

La diferenciación por nicho incluye arquitectura de información, no solo colores. Taproom destaca estilos/perfiles, eventos y visitas; restaurante destaca sucursal, horario, modalidad y disponibilidad; servicios destaca oferta, prueba y consulta.

## Catálogo de componentes

Componentes comunes: navegación, hero, oferta, evidencia, galería, FAQ, CTA contextual, mapa/directorio, selector de idioma, avisos de estado, tabla, filtros, diálogo, formulario, uploader, historial y comparación de versiones.

Componentes gastronómicos: categoría/producto/modificadores, disponibilidad, selector de sede/modalidad, carrito, cotización, seguimiento, tablero de cocina, cuenta de mesa, tarjeta de club y encuesta. Cada uno declara datos requeridos, variantes, estados vacíos/error/carga, teclado y eventos.

Componentes de entrega: ficha de artefacto, fuente/cobertura, roadmap, matriz editorial, antes/después, simulador, aprobación y descarga. Las cifras simuladas llevan el estado visible y no se mezclan con métricas verificadas.

## Reglas de interacción esenciales

- Cambiar sede con carrito exige explicar qué productos/precios cambian; recalcular en servidor antes de confirmar un pedido.
- La modalidad “mostrar al mesero” informa que no se ha enviado una comanda. La modalidad integrada obtiene confirmación del backend.
- Guardar CMS conserva borrador. Preview es privada. Publicar muestra alcance y cambios; conflicto de versión obliga a comparar/releer.
- Un cambio de precio afecta nuevas cotizaciones; pedidos existentes conservan su snapshot.
- Un reembolso incierto aparece pendiente; no se ofrece repetirlo como si el primero hubiera fallado con certeza.
- Si faltan permisos, no mostrar controles operativos imposibles; el servidor también rechaza la acción.
- Simuladores presentan entradas, fórmula, supuestos y rango; nunca se titulan “ventas obtenidas” sin evidencia.

## Accesibilidad, móvil y rendimiento

Objetivos de producto: experiencia utilizable desde 320 px, teclado completo, foco visible, etiquetas y mensajes de error asociados, contraste comprobado y reducción de movimiento. Las tablas operativas deben ofrecer vista compacta sin ocultar acciones críticas. No depender únicamente de color para pago, pedido o aprobación.

Objetivos iniciales de rendimiento —a validar en perfiles de prueba acordados—: LCP ≤2.5 s, INP ≤200 ms y CLS ≤0.1 en páginas públicas; imágenes responsivas, video opcional con poster y carga diferida. Son metas, no resultados medidos en esta sesión. Seleccionar librerías de animación solo cuando el recorrido las justifique.

## Diseño de la entrega

Cada proyecto produce un índice navegable, un resumen para decisión y anexos técnicos. HTML, PDF y presentaciones derivan de la misma fuente; no mantener tres cifras distintas editadas a mano. El portal distingue público, cliente autenticado, agencia y operación restringida. `noindex` nunca reemplaza el control de acceso.

La aceptación registra artefacto y versión, persona/rol, fecha, observaciones y alcance. Aceptar una propuesta visual no activa automáticamente pagos, redes sociales o despliegue. Las autorizaciones vigentes de la sesión o del contrato operativo se conservan dentro de su alcance.
