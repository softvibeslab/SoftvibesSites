# Multimarca y multitenant

**Estado: recipe.** Contrato y guía de implementación; este directorio no contiene un servicio ejecutable ni una integración conectada.

Separar marcas y usuarios en un servicio compartido.

## Contrato

Cada entidad persistida pertenece a un tenant explícito. Resolver tenant desde identidad autenticada y contexto permitido, nunca confiar solo en un parámetro del navegador. Separar dominio, marca, configuración y permisos de los datos comerciales. Un usuario puede pertenecer a varios tenants mediante membresías explícitas.

## Implementación propuesta

1. Definir tenants, usuarios, membresías/roles y entidades con tenant_id.
2. Aplicar filtros/autorización en todas las lecturas, escrituras, exportaciones y búsqueda; incluir claves de caché y rutas de medios.
3. Preparar onboarding idempotente con semilla ficticia y estados de configuración pendiente.
4. Diseñar migraciones, backups y borrado por tenant con evidencia de alcance.

## Aceptación

- Usuario de A no consulta ni modifica IDs de B, incluso con URL o payload manual.
- Exportación, búsqueda, archivos y caché no mezclan marcas.
- Dos altas repetidas no duplican tenant ni datos.
- Rol editor no publica/administra usuarios si el contrato no lo permite.
- Restaurar A no reemplaza B; probar sobre datos ficticios.

## Límite

Cambiar logo y colores no implementa aislamiento multiusuario. Este módulo requiere backend, modelo de permisos y pruebas propias antes de producción.