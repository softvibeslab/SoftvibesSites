# Asistente de voz

**Estado: recipe.** Contrato y guía de implementación; este directorio no contiene un servicio ejecutable ni una integración conectada.

Preparar conversaciones sustentadas y transferencia humana.

## Contrato

Definir canal, rol, idioma, zona horaria, datos consultables, acciones permitidas y transferencia. Separar respuesta informativa de agenda, pedido o modificación. Una reserva solo se confirma al recibir resultado verificable de la herramienta.

## Implementación propuesta

1. Construir base de hechos con fecha, oferta vigente, disponibilidad consultable y desconocidos.
2. Diseñar saludo, preguntas mínimas, aclaración, interrupción, reintento y escalamiento.
3. Seleccionar proveedor y configurar credenciales en destino; definir grabación, retención y avisos según alcance y requisitos aplicables.
4. Modelar llamadas a herramientas con validación, idempotencia y fallos controlados.
5. Probar con datos ficticios antes de conectar números reales o agenda.

## Aceptación

- No inventa precios, disponibilidad ni confirmaciones.
- Ambigüedad de fecha/hora se aclara usando la zona del proyecto.
- Fallo de herramienta se explica sin fingir éxito.
- Dos intentos no duplican reserva/solicitud.
- Interrupciones y silencios no hacen perder contexto crítico.
- Transferencia humana funciona y datos privados no aparecen en registros innecesarios.

## Límite

No incluye número, telefonía, voz sintetizada, grabación ni agenda activos. Una skill/prompt instalado no es una llamada disponible.