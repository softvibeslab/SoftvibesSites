# Catálogo de patrones reutilizables

Estos patrones expresan decisiones de diseño y aceptación. Su presencia aquí no demuestra que todos estén implementados en cada starter.

| Patrón | Cuándo conviene | Contrato observable | Prueba que lo acredita |
|---|---|---|---|
| Una fuente canónica | Landing, análisis y agente comparten hechos | Cambiar un hecho actualiza salidas derivadas sin editar copias a mano | Modificar dato ficticio y regenerar todas las vistas |
| Evidencia con estado | Investigación pública o incompleta | Hecho, declaración, inferencia y propuesta tienen reglas distintas | Fuente fallida conserva pendiente, no ausencia |
| CTA con contexto | Catálogo o varias ofertas | Mensaje identifica servicio/producto elegido | Cambiar selección modifica resumen correcto |
| Contacto pendiente honesto | Falta canal comercial validado | Copiar consulta, sin fingir envío a la marca | Sin número no aparece enlace a un destino ficticio |
| Borrador separado | Edición de contenido publicado | Guardar no cambia público; publicar sí | Comparar respuesta pública antes/después |
| Revisión optimista | Dos editores o propuestas IA | Revisión antigua falla sin sobrescribir | Dos clientes editan la misma versión; segundo recibe conflicto |
| Restore a borrador | Recuperar versión editorial | No publica ni modifica transacciones | Restaurar conserva publicado y pedidos |
| Preview privada | Revisar contenido no aprobado | Acceso controlado en servidor | Anónimo no obtiene contenido, ni por API |
| Medios con manifiesto | Biblioteca audiovisual | Origen, derechos, alt y derivados enlazados | Archivo sin derechos no pasa a salida aprobada |
| HTML inicial coherente | SEO y contenido servido por CMS | Metadatos reflejan publicación actual | Leer respuesta sin JS después de publicar |
| Catálogo vs transacciones | Ecommerce o reservas | Editar textos no modifica stock ni pago | Publicar portada conserva órdenes/reservas |
| Datos por tenant | SaaS/multimarca | Aislamiento en servidor y almacenamiento | Usuario A no puede leer/escribir IDs de B |
| Tour progresivo | Onboarding con datos complejos | Guía enlaza a evidencia y admite exploración libre | Saltar/cerrar tour conserva navegación |
| Alternativa estática | Animación o video | Mensaje y CTA disponibles sin efectos | reduced-motion y fallo de video no bloquean |
| Exportación segura | CSV/XLSX/HTML | Texto externo no se ejecuta como fórmula o HTML | Valores con =, +, -, @ y tags se mantienen texto |
| Paquete por lista permitida | Release para terceros | Solo archivos seleccionados y hashes verificables | Un archivo privado añadido no aparece en ZIP |

## Elección del alcance

Preferir el menor conjunto que resuelva el recorrido real. Un sitio de servicios puede necesitar contenido estático y contacto; una tienda de piezas únicas necesita transacciones; un editor de recetario necesita versiones y medios. No agregar marketplace, grafo 3D o IA editorial solo porque existen como receta.

## Procedencia y madurez

El framework destila prácticas en documentos originales y ejemplos ficticios. Cada implementación se evalúa por sus pruebas presentes; cada receta declara su estado. Una documentación extensa, un despliegue histórico o una captura no sustituyen ejecución reproducible en el entorno actual.
