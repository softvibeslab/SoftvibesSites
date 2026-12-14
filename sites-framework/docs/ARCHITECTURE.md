# Arquitectura de la distribución

## Contratos

Núcleo Python estándar, sin dependencias externas. `scripts/framework.py` es la CLI de catálogo, creación, validación, render, matrices, auditoría y empaquetado.

`framework.config.example.json` configura la agencia. Cada proyecto tiene `project.json`, `sources.json`, `content.csv` y una carpeta `site/` generada. Los originales de clientes permanecen fuera del repositorio.

Contrato de `project.json` versión 1.0:

```json
{
  "schema_version": "1.0",
  "project_id": "estudio-demo",
  "brand": {"name": "Estudio Demo", "tagline": "Servicios con claridad", "description": "Demostración ficticia", "accent": "#136f63"},
  "niche": "professional-services",
  "locale": "es-MX",
  "timezone": "America/Mexico_City",
  "currency": "MXN",
  "domain": "https://example.com",
  "demo": true,
  "contact": {"email": "", "whatsapp": ""},
  "conversion": {"label": "Preparar consulta", "goal": "consultation"},
  "offers": [{"id": "servicio-1", "title": "Diagnóstico", "description": "Revisar prioridades y próximos pasos", "price": null}],
  "faq": [{"question": "¿Cómo comenzar?", "answer": "Prepara tu consulta para revisar el alcance."}],
  "findings": [{"id": "hallazgo-1", "title": "Validar la oferta", "detail": "Ejemplo de hipótesis por confirmar", "status": "proposal", "source_ids": []}],
  "starter": "static",
  "modules": []
}
```

`sources.json` contiene `schema_version` y `sources` con id, title, url, consulted_at, status, notes. El esquema detallado y las validaciones viven en `schemas/` y la CLI.

## Capas

1. `skills/`, `workflows/`, `knowledge/`: procedimientos y conocimiento original destilado, cargado según tarea.
2. `schemas/`, `templates/`, `registry/`: contratos y selección de bases.
3. `starters/`: implementaciones independientes static, astro-php, node-editorial, python-cms y gastronomy. Cada una documenta runtime y limitaciones. Gastronomy deja `brand.json`, `onboarding.json` e `intake/` para un restaurante; el motor de menú lee esa marca y no la trae escrita en el código.
4. `modules/`: recetas y contratos de módulos opcionales; no se presentan como sistemas externos ya conectados.
5. `adapters/`: instrucciones y empaquetado para Hermes, Codex y Claude.
6. `scripts/`, `tests/`: generadores, exportadores, auditoría, instalación y release verificable.

El sitio estático consume el contrato común. Los starters de CMS documentan su propio contrato editorial; no se promete intercambiabilidad de bases de datos.

## Distribución

Una fuente de skills; instalación opcional con copia del contexto requerido. Un repositorio Git nuevo sin historial de clientes. Manifiesto SHA-256 y ZIP reproducible. `private/`, `release/`, proyectos generados, datos locales, secretos y dependencias se excluyen del paquete.
