# Del corpus a una matriz editorial

## Tres tablas distintas

1. **Piezas observadas:** una fila por publicación/plataforma con ID, URL, fecha, texto y métricas.
2. **Ideas y relaciones:** una fila por vínculo justificado entre piezas; conservar tipo y evidencia.
3. **Plan editorial:** una fila por pieza futura con audiencia, objetivo, pilar, formato, canal, CTA, activo, responsable, fecha, estado y métrica.

No mezclar historial con calendario futuro ni llamar “ideas” al total bruto de publicaciones. Una misma idea puede generar varios formatos, cada uno con estado y medidas propios.

## Clasificación

Elegir pilar principal por propósito explícito y registrar razón. Mantener etiquetas transversales: patrocinio, formato, serie, audiencia y etapa comercial. La ausencia de una bandera de publicidad no demuestra ausencia de acuerdo comercial. Una relación temática no prueba que dos videos sean el mismo.

## Derivación de contenido

Una pieza larga puede producir clips, artículo, carrusel, FAQ y correo. Seleccionar derivados según mensaje y capacidad; no imponer una cuota fija. Conservar fuente y segmento para volver al contexto. No cortar una declaración hasta invertir su sentido ni convertir una transcripción automática en cita aprobada.

## Publicación y aprendizaje

Un CTA principal por pieza. Vincular activo y oferta; asignar responsable y criterio de aprobación. Publicar en un CMS y publicar en una red son acciones diferentes. Registrar resultados con ventana temporal y denominadores; no comparar una pieza recién publicada con otra acumulada durante meses sin indicarlo.

## Exportación

El proyecto usa `content.csv` conforme al esquema vigente. Los anexos de investigación pueden tener columnas adicionales. Exportar CSV en UTF-8, XLSX con texto explícito para datos externos y HTML escapado. Neutralizar celdas que pudieran interpretarse como fórmulas; no modificar silenciosamente el corpus original. Verificar conteos y caracteres acentuados en los tres formatos.

## Ejemplo ficticio

Una guía larga sobre elegir un servicio puede generar una FAQ para la ficha, un video sobre una objeción y un correo voluntario con checklist. Las tres piezas comparten idea y fuente, pero conservan canales, CTA y estados independientes. Ninguna publicación se cuenta como venta.
