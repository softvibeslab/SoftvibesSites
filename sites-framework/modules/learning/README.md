# Formación y workshop

**Estado: recipe.** Contrato y guía de implementación; este directorio no contiene un servicio ejecutable ni una integración conectada.

Organizar contenidos, acceso, progreso y evaluación.

## Contrato

Separar catálogo público, inscripción, acceso al curso y progreso. Definir curso, módulo, lección, recurso, evaluación e intento con IDs estables. El progreso pertenece al alumno autenticado; ver una pantalla no demuestra aprendizaje ni certificación.

## Implementación propuesta

1. Diseñar objetivos por lección y evidencia de logro; derivar contenido del material autorizado.
2. Establecer acceso, fechas, modalidad, requisitos y soporte; integrar pagos solo mediante el módulo de comercio.
3. Guardar progreso y evaluaciones en servidor con autorización por alumno/curso.
4. Proteger recursos restringidos y separar vista pública de administración editorial.
5. Definir política de reintentos, cambios de versión y conservación de progreso.

## Aceptación

- Alumno sin inscripción no obtiene contenido protegido ni su API.
- Usuario A no modifica progreso/resultado de B.
- Recargar o reintentar no duplica inscripción ni intentos consumidos.
- Edición de una lección no borra progreso sin migración explícita.
- Videos tienen alternativa textual o recursos accesibles según alcance.
- Certificado, si existe, usa criterio verificable y no atribuye acreditación no autorizada.

## Límite

No hay LMS, videoconferencia ni proveedor de certificados conectado. La receta requiere implementar persistencia, acceso y evaluaciones.