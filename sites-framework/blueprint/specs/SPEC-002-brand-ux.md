# SPEC-002 · Marca, presets y portal

Depende de SPEC-001. Usuarios: diseñador, agencia y cliente. Base: estructura de portales y guías de Chez; templates/dirección visual del framework.

## Requisitos

- B01. `BrandPack` incluye logo, favicon, tokens semánticos, tipografías con procedencia, tono/glosario, locale y recursos autorizados. Logos y texto se validan como datos, sin CSS/JS arbitrario.
- B02. Resolver identidad de producto, agencia y negocio con precedencia declarada por superficie. El paquete Agency puede cambiar la marca del proveedor sin alterar la identidad del cliente.
- B03. Un preset fija módulos, layouts, secciones, vocabulario y flujos; no guarda datos de un cliente real. La configuración elige `table-summary` o `dine-in` explícitamente.
- B04. Componentes con estados loading/empty/error/disabled/success, teclado/foco y variante móvil. Secciones apagadas no dejan links rotos o CTAs invisibles.
- B05. Portal privado de entrega con permisos, versión, fuente editable, descargas, feedback y aprobación. Aprobación de copy no se propaga a pagos o despliegue.
- B06. QR genera URL de deployment verificada y `branch_id` cuando proceda. Si el destino es demo, la pieza imprimible lo declara. Un cambio de dominio genera nueva versión o redirección ensayada.

## Pantallas mínimas

Proyecto/resumen; onboarding; fuentes/pendientes; diseño/preset; preview responsive; catálogo de artefactos; comparación de versiones; entrega/aceptación; historial. Cada pantalla debe mostrar cliente y entorno. Los usuarios de negocio no ven instrucciones internas del agente.

## Aceptación

1. Cambiar agency brand altera portal/manual/firma del proveedor y conserva marca del negocio en menú y comprobantes.
2. Textos largos y dos idiomas no producen overflow a 320 px ni esconden el CTA.
3. Tema con contraste insuficiente se rechaza o señala antes de aprobación; foco y estados no dependen solo del color.
4. Navegar por teclado permite completar onboarding y revisar/aceptar un artefacto.
5. Con reduced-motion o video fallido existe contenido y control equivalentes.
6. Un anónimo no descarga propuesta/manual privados adivinando URL; `noindex` no es el mecanismo de protección.
