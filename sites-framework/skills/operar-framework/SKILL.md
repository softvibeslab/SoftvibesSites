---
name: operar-framework
description: "Orquesta proyectos con Sites Framework desde un clon o una instalación autocontenida. Usar para iniciar una landing, un diagnóstico, una matriz editorial o una entrega white label, y para elegir qué skill aplicar sin cargar todo el repositorio."
---

# Operar el framework

## Procedimiento

1. Localizar la raíz del paquete: dos niveles sobre este archivo. Leer `AGENTS.md`, `docs/ARCHITECTURE.md` y el README de la distribución. Resolver cada ruta desde allí; el directorio de trabajo del usuario puede ser distinto.
2. Ejecutar `python3 scripts/framework.py doctor` y `python3 scripts/framework.py list` desde esa raíz. Distinguir componentes disponibles, recetas y servicios externos pendientes.
3. Identificar el directorio y la petición exactos. Leer sus instrucciones y revisar Git si existe. Mantener originales y cambios ajenos.
4. Definir resultado verificable y entradas faltantes en el brief. Pedir solo datos que cambien el alcance; continuar el trabajo independiente. Una solicitud de plan no autoriza publicar ni desplegar.
5. Elegir las skills de la tabla siguiente y abrir únicamente sus referencias necesarias.
6. Mantener un registro de decisiones, evidencias y comprobaciones. Entregar archivos navegables y límites concretos; no describir una receta como sistema funcionando.

| Resultado pedido | Secuencia mínima |
|---|---|
| Nueva landing | inventario-y-base → investigacion-con-evidencia → estrategia-y-oferta → direccion-visual → construir-landing → qa-y-entrega |
| Diagnóstico | investigacion-con-evidencia → diagnostico-y-benchmark → estrategia-y-oferta |
| Matriz editorial | investigacion-con-evidencia → sistema-de-contenido → conversion-y-medicion |
| CMS o agente | inventario-y-base → cms-y-medios o agentes-de-marca → qa-y-entrega |
| Distribución reutilizable | empaquetar-whitelabel → qa-y-entrega |

Invocar por nombre o leer `skills/<nombre>/SKILL.md` dentro de este paquete. Mantener integraciones opcionales; no exigir una cuenta externa para investigar archivos o generar el ejemplo local.

## Recursos

- [Workflow](../../workflows/00-ciclo-completo.md): entradas, entregables y criterios de salida.
- [Conocimiento](../../knowledge/patterns.md): consultar al resolver decisiones y límites.
- [Plantilla brief.md](../../templates/brief.md).
- [Plantilla decision-de-base.md](../../templates/decision-de-base.md).
- [Plantilla entrega.md](../../templates/entrega.md).

Resolver los comandos desde la raíz de esta distribución, nunca desde una ruta personal fija. Conservar datos privados del proyecto fuera de las salidas públicas.
