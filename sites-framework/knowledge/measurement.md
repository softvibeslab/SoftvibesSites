# Contrato de medición comercial

| Estado | Evidencia mínima | No demuestra |
|---|---|---|
| Visita | Página observada por instrumentación definida | Persona única o intención |
| Intención | CTA activado | Mensaje enviado |
| Consulta preparada | Resumen generado en navegador o servidor | Recepción por el negocio |
| Consulta recibida | Señal de canal o confirmación operativa | Cualificación |
| Oportunidad cualificada | Criterios acordados registrados | Venta |
| Propuesta enviada | Registro verificable de entrega | Aceptación |
| Venta confirmada | Aceptación conforme al proceso del negocio | Cobro |
| Cobro confirmado | Registro conciliado del proveedor/operación | Margen neto ni ausencia de devolución |

## Evento

Definir nombre, disparador, fuente, entidad, ID de deduplicación, propiedades permitidas, ventana y responsable. Guardar origen/campaña sin teléfonos, correos, nombres ni contenido del mensaje en URLs/analytics. Definir retención y acceso según necesidad del proyecto.

## Tasas

Una tasa necesita numerador, denominador, cohorte y periodo compatibles. Ejemplo: sesiones con clic de contacto / sesiones de landing, deduplicadas por sesión. No dividir ventas históricas entre clics de una campaña reciente. Conservar categoría desconocida para atribución no identificable.

## Experimentos

Especificar pregunta, hipótesis, cambio, población, métrica principal, guardrails, duración, mínimo informativo y regla de decisión antes del resultado. Usar línea base para dimensionar; no imponer un número universal. Documentar cambios simultáneos y volumen insuficiente. Un antes/después sin control de condiciones no demuestra causalidad.

## Comercio

Precio, stock, reserva y pago se resuelven en servidor o plataforma transaccional. Un retorno del navegador no confirma pago: consultar señal autenticada del proveedor. Procesar webhooks/idempotencia y reembolsos como estados; separar ventas brutas de ingresos netos. Un simulador local se etiqueta como tal y no se presenta como integración bancaria.

## Estado de la instrumentación

Usar diseñado, implementado, verificado localmente o verificado en destino. Reportar cuándo, dónde y con qué datos se probó. Un plan de eventos no significa que un proveedor esté conectado.
