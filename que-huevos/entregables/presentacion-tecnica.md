# Qué Huevos · Arquitectura

Una instancia de marca. Dos sedes. Datos separados por alcance.

## 01 · Configuración y código

HTML/CSS/JavaScript propios; backend Python estándar y SQLite. Código técnico seleccionado de una base del mismo subnicho y saneado. No se copiaron sus medios, catálogo, clientes, ventas o credenciales.

## 02 · Reglas de pedido

El servidor calcula precio y empaque, valida opciones y reserva stock/cupo. Cotizaciones versionadas e idempotencia evitan pedidos duplicados. Pago y fulfillment tienen estados independientes. Stripe es adaptador probado localmente, no una cuenta conectada.

## 03 · Expansión y edición

Licencias: consentimiento, límite de solicitudes, clave idempotente y versión de seguimiento. Solo owner accede a contactos. CMS: guardar, revisar, publicar y restaurar con control de conflictos. Briefs no equivalen a publicaciones sociales.

## 04 · Paquete reproducible

Fuentes editables, diez SPECS, 33 familias trazadas, matriz CSV/XLSX/HTML, scripts y pruebas. ZIP sin bases ni secretos. Arranque limpio genera cuentas nuevas. Originales, derechos pendientes y configuración permanecen explícitos.

## 05 · Camino a white label

La instancia valida patrones para entregas Softvibes. El producto para agencias y el SaaS requieren una fase posterior con tenants, facturación, aislamiento, migraciones, cuotas y operación. Una sucursal no es un tenant y una licencia de marca no es una licencia de software.
