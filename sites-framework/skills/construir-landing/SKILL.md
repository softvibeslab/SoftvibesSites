---
name: construir-landing
description: "Implementa una landing o micrositio desde una base seleccionada y datos validados. Usar cuando el encargo ya tiene oferta, dirección visual y contenido suficientes para construir o adaptar un sitio."
---

# Construir una landing

## Procedimiento

1. Verificar base, contrato de `project.json`, fuentes y medios. Ejecutar `python3 scripts/framework.py init --config CONFIG --output PROJECTDIR` para un proyecto nuevo; no sobrescribir uno existente.
2. Validar con `python3 scripts/framework.py validate PROJECTDIR`. Para la salida estática común, ejecutar `python3 scripts/framework.py render PROJECTDIR`; para otro starter, seguir su README y su runtime.
3. Construir jerarquía semántica, oferta, pruebas reales, preguntas y acción principal. Mantener contenido útil sin JavaScript cuando el stack lo permita.
4. Preparar consulta con contexto de servicio/producto. Si falta destino validado, permitir copiar resumen o mostrar estado pendiente; no fingir envío ni usar contacto de otra marca.
5. Reemplazar todos los identificadores de plantilla: títulos, metadatos, schema, imágenes, contactos, dominios, analítica y mensajes. Mantener datos privados fuera de `site/`.
6. Comprobar rutas, anclas, responsive, teclado, medios y recorrido principal. Entregar instrucciones locales y evidencia; publicar solo con autorización vigente para destino concreto.

El generador común no configura CMS, cuentas, analytics ni servicios externos. Elegir módulos por necesidad y declarar lo que está implementado. Una receta de módulo no añade funcionalidad por incluir su ID.

## Recursos

- [Workflow](../../workflows/07-construir-landing.md): entradas, entregables y criterios de salida.
- [Conocimiento](../../knowledge/patterns.md): consultar al resolver decisiones y límites.
- [Plantilla copy-de-pagina.md](../../templates/copy-de-pagina.md).
- [Plantilla decision-de-base.md](../../templates/decision-de-base.md).
- [Plantilla qa.md](../../templates/qa.md).

Resolver los comandos desde la raíz de esta distribución, nunca desde una ruta personal fija. Conservar datos privados del proyecto fuera de las salidas públicas.
