# Contratos de ejemplo — versión propuesta

Estos cinco JSON son **ejemplos de diseño para schemas futuros**, no configuración compatible con la CLI v1 actual. No ejecutan acciones, no contienen credenciales y no prueban que los módulos estén implementados. El sufijo `2.0-proposed` evita confundirlos con el schema vigente `1.0`.

| Archivo | Contrato |
|---|---|
| [agency.example.json](agency.example.json) | Marca del proveedor, idiomas y vías de distribución |
| [project.example.json](project.example.json) | Organización, preset, módulos, familias y datos pendientes |
| [module.example.json](module.example.json) | Estado, dependencias, capacidades y criterio de aceptación |
| [artifact.example.json](artifact.example.json) | Fuente editable, formatos, checks, audiencia y aceptación |
| [workflow.example.json](workflow.example.json) | Pasos, dependencias, presupuesto y efectos |

## Validaciones que deberá implementar SPEC-001

Campos desconocidos y tipos erróneos se rechazan; IDs y versiones obligatorios; todos los módulos/familias/fuentes/dependencias existen; DAG sin ciclos; rutas de salida permanecen dentro del proyecto; visibilidad no se infiere del nombre de archivo. Un `secret_ref` es referencia privada, nunca el secreto. No aceptar URLs no permitidas o código arbitrario como tema.

La implementación deberá incorporar JSON Schema versionado y validación referencial adicional. Los ejemplos se comprobaron como JSON válido y por relaciones concretas del paquete; **no se ejecutó un validador de schemas futuros**, que todavía no existe. La compatibilidad con v1 requiere un migrador explícito, no renombrar `schema_version`.

## Política de generación

`Artifact.representations` empieza vacío hasta generar y verificar archivos reales. `input_digest`, `accepted_at` y `accepted_by` permanecen null cuando aún no hay ejecución/aceptación. No inventar hashes, receipts o identidades para que una demo parezca una entrega terminada.

`Workflow.publish_included=false` representa este ejemplo local. Otros workflows podrán publicar únicamente con una autorización vigente para el efecto y destino. El esquema de autorización vive fuera del contenido importado y no se transfiere entre clientes.
