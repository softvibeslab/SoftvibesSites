---
name: qa-y-entrega
description: "Verifica una landing, CMS, contenido o paquete antes de entregar. Usar para control de calidad, revisión responsive, evaluación de evidencia, handoff y preparación de una publicación autorizada."
---

# Verificar y entregar

## Procedimiento

1. Leer los criterios acordados y el alcance. Ejecutar `python3 scripts/framework.py validate PROJECTDIR` y las comprobaciones propias del starter con datos aislados.
2. Recorrer la acción principal de principio a fin; comprobar casos vacíos, contactos pendientes, entradas inválidas y fallos de almacenamiento/red si aplican.
3. Revisar móvil, escritorio, teclado, foco, contraste, reduced-motion, medios, rutas, metadatos y errores de consola. Comprobar contenido esencial sin JavaScript cuando esté previsto.
4. Revisar separación entre datos internos y salida pública, identidades heredadas y afirmaciones sin fuente. `noindex` limita indexación, no acceso.
5. Registrar cada resultado con comando o paso, entorno, fecha, resultado observado y limitación. Diferenciar prueba ejecutada de caso pendiente y de reporte histórico.
6. Entregar ruta local, archivos editables, comandos de uso, cambios, verificación, pendientes y operación básica. Si existe publicación autorizada, preparar primero un artefacto concreto y validar después el destino real.

No repetir pruebas amplias sin cambios o motivos nuevos. Para lógica no trivial, incluir una verificación reproducible que cubra el fallo relevante; no limitarse a probar que existe un texto.

## Recursos

- [Workflow](../../workflows/11-qa-y-entrega.md): entradas, entregables y criterios de salida.
- [Conocimiento](../../knowledge/lessons.md): consultar al resolver decisiones y límites.
- [Plantilla qa.md](../../templates/qa.md).
- [Plantilla entrega.md](../../templates/entrega.md).

Resolver los comandos desde la raíz de esta distribución, nunca desde una ruta personal fija. Conservar datos privados del proyecto fuera de las salidas públicas.
