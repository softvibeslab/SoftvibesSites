# Entrega white label y Qué Huevos

Entrega del 14 de diciembre de 2026, subida por solicitud del propietario del workspace. Esta rama añade el sistema reutilizable, el blueprint y el piloto de Qué Huevos. No despliega servicios ni activa cobros o mensajes.

- [Framework y guía de uso](sites-framework/README.md)
- [Blueprint: análisis, diseño, roadmap y SPECS](sites-framework/blueprint/README.md)
- [Qué Huevos: arranque y contenido de entrega](que-huevos/README.md)
- [Plan de implementación](que-huevos/docs/03-plan.md)
- [QA y límites](que-huevos/docs/qa.md)

## Paquetes completos

- [White label ZIP](sites-framework/release/2026-12-14/softvibes-white-label-2026-12-14.zip) · [SHA-256](sites-framework/release/2026-12-14/softvibes-white-label-2026-12-14.zip.sha256)
- [Qué Huevos ZIP](que-huevos/release/que-huevos-piloto-2026-12-14.zip) · [SHA-256](que-huevos/release/que-huevos-piloto-2026-12-14.zip.sha256)

Los archivos fuente se extrajeron de esos paquetes verificados. El blueprint se ubica en `sites-framework/blueprint/` para poder consultarlo directamente en GitHub. Los ZIP conservan su estructura original y sus hashes.

## Ejecutar Qué Huevos

```sh
cd que-huevos
sh scripts/start.sh
```

Abrir http://127.0.0.1:8108/. El primer arranque genera credenciales locales nuevas. Leer README para entrar al centro de entrega protegido. No servir la raíz del repositorio con un servidor estático.

## Verificación

Qué Huevos: 42 pruebas aprobadas, 109 enlaces del portal comprobados y arranque desde ZIP limpio con dos sedes, 102 productos, dos medios y cero pedidos/solicitudes. Framework: 39 pruebas de su distribución según registro de validación. Los ZIP tienen CRC y SHA-256 verificados.

No se incluyen bases locales, contraseñas, sesiones, dependencias instaladas ni cambios pendientes de otros clientes. Los activos públicos de Qué Huevos conservan su procedencia y derechos pendientes de aprobación; la investigación de redes tiene cobertura parcial. El SaaS multiempresa está especificado como evolución, no implementado.

## Publicación de la demostración

[Informe ejecutivo](que-huevos/docs/09-informe-ejecutivo.md) · [Estado del despliegue](que-huevos/docs/10-despliegue.md). Aplicación activa en https://quehuevos.softvibes.art/ con HTTPS y renovación automática. Informe público en /informe/; centro de entrega y ZIP protegidos por sesión. Código de despliegue y respaldos incluido, sin credenciales.
