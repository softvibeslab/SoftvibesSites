# Procedencia y alcance de la extracción

Fecha de corte: 2026-12-02.

Se revisaron 79 carpetas visibles del workspace autorizado: proyectos, productos, variantes, herramientas y archivos. El catálogo original contenía 47 entradas, con omisiones y clasificaciones heredadas. La revisión incluyó documentación, configuración pública de proyectos, muestras de implementación y pruebas existentes. No equivale a una revalidación funcional de todas las instalaciones originales.

`registry/extraction-summary.json` conserva identificadores anónimos, nichos, decisiones y hashes de documentos técnicos de referencia. El mapa entre esos identificadores y los proyectos de origen se mantiene exclusivamente en `private/extraction-inventory.csv` en la copia de trabajo del titular. No se incluye en Git ni ZIP. Los hashes prueban identidad de un archivo inspeccionado, no derechos de distribución ni eficacia comercial.

## Qué se conserva

- Procedimientos originales destilados para investigar, diagnosticar, planear contenido, elegir base, construir, verificar y entregar.
- Modelos de evidencia, contenido, medios, conversión y conocimiento con ejemplos ficticios.
- Arquitectura neutral Astro/PHP y nuevas implementaciones acotadas Node/Python.
- Patrones de multiempresa, comercio, formación, mediahub, voz, CRM y narrativa visual, marcados como recetas.
- Lecciones de contaminación de plantillas, discrepancias de fuentes, CMS sin persistencia, sincronización de build, estados de publicación y medición.

## Qué se excluye

Marcas y contenidos de clientes, contactos reales, fotografías, transcripciones, contratos, prospectos, bases operativas, respaldos, sesiones, claves, dominios de infraestructura, configuraciones privadas, historias Git anteriores y repositorios externos completos. Tampoco se copian las skills del sistema o plugins del entorno por el hecho de estar instalados.

Las habilidades aquí creadas no se presentan como registros históricos de las skills invocadas durante cada proyecto. Son procedimientos nuevos que sintetizan lo observado.

## Estado de capacidades

| Tipo | Significado |
|---|---|
| implemented | Código incluido; ver pruebas y límites del informe de validación. |
| recipe | Contrato, procedimiento y aceptación incluidos; implementación específica pendiente. |
| reference-only | Referencia de investigación; código externo no redistribuido. |
| exclude-payload | Se evaluó el elemento y se conservó únicamente la clasificación o lección. |

La cobertura se mide por fuentes evaluadas y patrones conservados. No presupone que cada carpeta de origen aporte un módulo ejecutable distinto.
