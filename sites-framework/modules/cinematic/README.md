# Experiencia visual y recorridos

**Estado: recipe.** Contrato y guía de implementación; este directorio no contiene un servicio ejecutable ni una integración conectada.

Añadir movimiento y narración sin bloquear contenido o conversión.

## Contrato

Definir qué explica cada escena y cómo se accede al mismo contenido sin animación. Mantener navegación, lectura y CTA independientes de WebGL/video. Todo medio tiene derechos, poster/alternativa y presupuesto de peso acordado.

## Implementación propuesta

1. Diseñar historia por etapas y jerarquía antes de efectos.
2. Implementar escenas con carga progresiva y suspensión fuera de pantalla.
3. Respetar reduced-motion, controles de reproducción y navegación de teclado.
4. Preparar alternativa estática ante dispositivo lento, falta de JS o fallo de video.
5. Instrumentar rendimiento y abandono sin capturar datos personales.

## Aceptación

- CTA y contenido central existen antes de cargar medios pesados.
- reduced-motion evita desplazamientos intensos y mantiene significado.
- Navegación no atrapa foco ni obliga a un gesto específico.
- Video fallido conserva poster/texto; audio no inicia sin interacción cuando no corresponde.
- Móvil de ancho reducido no produce overflow y permite saltar el recorrido.
- Presupuesto de recursos se comprueba en la versión entregada.

## Límite

No incluye librería comercial, motor 3D, plantillas ni medios de terceros. Los efectos son opcionales y requieren implementación/QA según el starter.