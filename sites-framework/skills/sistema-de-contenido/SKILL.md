---
name: sistema-de-contenido
description: "Normaliza piezas, agrupa ideas y construye una matriz editorial exportable. Usar para auditar publicaciones, derivar pilares, planificar contenido por canal o conectar un mediahub con campañas y medición."
---

# Construir sistema de contenido

## Procedimiento

1. Inventariar piezas con ID por plataforma, URL, fecha y alcance de lectura. Excluir autores ajenos de la muestra propia; registrar exclusiones.
2. Asignar pilar principal con razón de clasificación y etiquetas transversales. Publicidad, formato y audiencia no tienen que competir como un mismo eje.
3. Vincular publicaciones a una idea común solo con evidencia; conservar diferencia entre coincidencia, relación temática y vínculo pendiente.
4. Construir matriz que conecte audiencia, necesidad, pilar, formato, canal, activo, CTA, responsable, fecha, estado y medida. No llenar calendario con temas sin propósito.
5. Derivar varias piezas de una fuente conservando contexto, derechos y referencia. Revisar subtítulos y cifras antes de convertirlos en copy.
6. Exportar la matriz del proyecto con `python3 scripts/framework.py matrix PROJECTDIR --format csv`, `--format xlsx` o `--format html`. Validar conteos, Unicode, enlaces y neutralización de fórmulas.

Usar el contrato real de `content.csv` de la distribución. Los campos ampliados de las plantillas son anexos editoriales; no añadir columnas al contrato sin revisar esquemas y exportadores. Publicar en el CMS no significa publicar en redes.

## Recursos

- [Workflow](../../workflows/05-sistema-de-contenido.md): entradas, entregables y criterios de salida.
- [Conocimiento](../../knowledge/content-system.md): consultar al resolver decisiones y límites.
- [Plantilla content-matrix.csv](../../templates/content-matrix.csv).
- [Plantilla content-linking.csv](../../templates/content-linking.csv).
- [Plantilla asset-manifest.csv](../../templates/asset-manifest.csv).

Resolver los comandos desde la raíz de esta distribución, nunca desde una ruta personal fija. Conservar datos privados del proyecto fuera de las salidas públicas.
