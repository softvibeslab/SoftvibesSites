# Sistema de templates por nicho — Playbook Softvibes

> Escrito para: el equipo Softvibes (y agentes) que generan sitios white-label de clientes a partir de un `cliente.config.json`.

Convierte el análisis de presencia digital de un prospecto en su **landing**, su **página /analisis interactiva** y su **/links**, sin tocar HTML a mano. Cada nicho tiene un molde derivado de los clientes reales del playbook (inmobiliaria ← Grupo Zamna / Vivemar, etc.).

Plan completo y taxonomía de los 8 nichos: [`../PLAN_TEMPLATES_NICHOS.md`](../PLAN_TEMPLATES_NICHOS.md).

## Uso

```bash
python3 render.py \
  --cliente ../../grupo-zamna-realty/cliente.config.json \
  --nicho inmobiliaria \
  --out _prueba/grupo-zamna
```

Salida (determinista: mismo config ⇒ mismo HTML):

```
<out>/
├── index.html            ← landing white-label con la marca del cliente
├── analisis/index.html   ← análisis interactivo (fugas, contadores, 3 tiers)
└── links/index.html      ← página tipo linktree propia (reemplaza al rentado)
```

`_prueba/` está en `.gitignore`: es salida generada, se regenera con el comando de arriba.

## Estructura

```
templates/
├── render.py               ← motor de render (solo stdlib, Python 3.9+)
├── esquemas/
│   ├── analisis.schema.json    ← contrato del análisis (extiende cliente.config.json)
│   ├── nicho.schema.json       ← contrato de nicho.config.json
│   └── mapeo-fugas-gaps.json   ← 17 fugas del playbook → gaps del catálogo AgenticOS
└── <nicho>/                ← un directorio por nicho
    ├── nicho.config.json       ← ADN del nicho: fugas típicas, contadores, tiers, FAQ, avatares, paleta default
    ├── landing.template.html
    ├── analisis.template.html
    ├── links.template.html
    ├── avatares.md             ← avatares del nicho para elegir ángulo de copy
    └── outreach.template.md    ← cadencia de 14 días (borradores; los envía Roger, nunca el agente)
```

## Nichos disponibles

| Nicho | Caso molde | Tema visual | Probado con |
|---|---|---|---|
| `inmobiliaria` | Grupo Zamna / Vivemar | Claro (verde/dorado) | `grupo-zamna-realty` |
| `salud` | Dra. Karla Duarte | Claro (petróleo/coral) | `karla-duarte-cirujana` |
| `restaurante` | Cisne Negro Cervecería | Oscuro cálido (ámbar) | config de prueba con datos públicos verificados de Cisne Negro |
| `marca-personal` | José Fuentes Baldwin | Oscuro premium (negro/dorado) | `jose-fuentes-baldwin` (config pre-revisión) |

Notas de diseño: `salud` agrega sección de **credenciales verificables**; `restaurante` agrega **horario + dirección** (campos `horario`/`direccion` del config) y JSON-LD `Restaurant`; `marca-personal` funciona **sin WhatsApp** (si `contacto.whatsapp` falta o es `[PENDIENTE]`, los CTAs caen a LinkedIn/Instagram DM) y usa JSON-LD `Person`. Las paletas oscuras de clientes (claves `dorado`, `hueso`, `papel`, `superficie`) se resuelven solas.

## Contrato de entrada

Dos JSON:

1. **`cliente.config.json`** — el que ya produce `/chamba` (referencia: `karla-duarte-cirujana/cliente.config.json`). Compatible con las variantes existentes: hallazgos como strings u objetos, paletas con claves distintas (`ink/deep/leaf/gold` o `primario/acento`…), `tiers` o `tiers_mxn`.
2. **`<nicho>/nicho.config.json`** — validable con `esquemas/nicho.schema.json`.

Campos nuevos opcionales del análisis (ver `esquemas/analisis.schema.json`): `nicho_detectado`, `avatar_probable`, `inventario_activos[]` y `gap_ref` por hallazgo (`gap-001`…`gap-007`, vía `esquemas/mapeo-fugas-gaps.json`).

## Sintaxis del template

| Token | Qué hace |
|---|---|
| `[[ruta.a.valor]]` | Interpola con escape HTML |
| `[[&ruta]]` | Interpola crudo (HTML permitido) |
| `[[#if ruta]] … [[/if]]` | Bloque condicional (truthy) |
| `[[#unless ruta]] … [[/unless]]` | Bloque condicional negado |
| `[[#each lista]] … [[/each]]` | Repite por elemento; dentro: `[[.]]`, `[[@index]]`, `[[@num]]` |

Los bloques anidan; el lookup sube por el stack de contextos (como Mustache).

`render.py` normaliza antes de renderizar: números de WhatsApp (10 dígitos → `52…` y arma `wa.me/?text=`), paleta por listas de preferencia, hallazgos string→objeto, contadores desde `nicho.contadores` × `cifras_reales` del cliente (máx. 5), tiers con enlace al WhatsApp de Softvibes, redes y fecha en español.

## Agregar un nicho nuevo

1. Copia el directorio del nicho más parecido (hoy `inmobiliaria/`).
2. Edita `nicho.config.json`: fugas típicas, contadores, tiers con precios, FAQ, avatares y paleta default. Valida contra `esquemas/nicho.schema.json`.
3. Ajusta las secciones de los 3 templates al lenguaje del nicho (p. ej. "propiedades" → "especialidades" en salud).
4. Reescribe `avatares.md` y `outreach.template.md` con los ángulos del nicho.
5. Prueba con un cliente real del repo y pasa el QA de abajo.

## QA antes de publicar (reglas del playbook)

- Todos los `wa.me` llevan `?text=` precargado.
- `noindex,nofollow` presente en las 3 páginas (los sitios de prospectos no se indexan).
- Cero tokens `[[…]]` sin resolver (render.py avisa por stderr).
- Solo datos públicos y verificables; lo que falte va como `[PENDIENTE]`, nunca inventado.
- Publicar requiere un "sí" explícito de Roger; los mensajes de outreach nunca se envían solos.
