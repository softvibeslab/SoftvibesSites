---
name: empaquetar-whitelabel
description: "Extrae procedimientos y componentes reutilizables y prepara un ZIP listo para un repositorio nuevo. Usar para distribuir el framework, crear una release, validar portabilidad o instalar skills con su contexto."
---

# Empaquetar white label

## Procedimiento

1. Registrar origen lógico, patrón, destino, transformación y derechos de cada pieza. Conservar procedimientos originales destilados; no redistribuir repositorios externos o plantillas comerciales por estar en el workspace.
2. Separar núcleo, starters, recetas y ejemplos ficticios. Eliminar identidad, contactos, medios, datos, credenciales, historial Git, endpoints y rutas de la máquina de origen.
3. Ejecutar `python3 scripts/framework.py audit PATH` sobre el árbol de distribución. Revisar los hallazgos; un escáner no demuestra ausencia total de secretos o derechos resueltos.
4. Preparar release con `python3 scripts/framework.py pack --output DIR`; verificar el ZIP resultante mediante `python3 scripts/framework.py verify ZIP`. Mantener manifiesto y resultados.
5. Extraer en un directorio temporal distinto, ejecutar doctor, generar un ejemplo ficticio, validarlo y comprobar matriz/sitio. Revisar que las skills instaladas resuelvan sus referencias sin depender del árbol original.
6. Entregar ZIP, versión, SHA-256, contenido, instrucciones de clonación/instalación y límites. Crear repositorio nuevo sin historial de clientes; push o publicación requieren autorización explícita.

Para instalar procedimientos, usar `python3 scripts/install_agent.py --agent codex --dest DIR`; revisar el resultado previo a `--install`. Cambiar `codex` por `hermes` o `claude` cuando corresponda. No sobrescribir instalaciones existentes ni duplicar skills canónicas como copias divergentes.

## Recursos

- [Workflow](../../workflows/12-empaquetar.md): entradas, entregables y criterios de salida.
- [Conocimiento](../../knowledge/lessons.md): consultar al resolver decisiones y límites.
- [Plantilla extraction-register.csv](../../templates/extraction-register.csv).
- [Plantilla release-checklist.md](../../templates/release-checklist.md).

Resolver los comandos desde la raíz de esta distribución, nunca desde una ruta personal fija. Conservar datos privados del proyecto fuera de las salidas públicas.
