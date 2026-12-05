# Plan — Templates por nicho/avatar a partir del inventario SoftvibesSites

> v1 · 5 dic 2026 · Fuente: barrido completo de SoftvibesSites (46 proyectos catalogados en index.html, ~30 clientes con artefactos) + reconstrucción del workflow `/chamba` y `prospecta-mvp`. Objetivo: convertir el playbook probado en **templates parametrizados por nicho** y en el **squad de análisis** que alimenta las misiones de AgenticOS (PLAN_MISIONES.md R5).

## 1 · Qué existe hoy (hallazgos del barrido)

**El workflow real** no es un squad de agentes: es la skill `/chamba` (y `prospecta-mvp` para lotes con Excel) — 9 pasos: captura determinista (`captura.py`: clasifica URLs, extrae cifras og, audita la web, screenshots) → captura profunda por fuente (Nimble para IG/TikTok/FB, Apify, yt-dlp, Maps) → verificación de fugas (mínimo 3 verificables + 1 gancho + cifras reales) → benchmark 5-10 competidores → landing desde inventario → análisis interactivo → outreach en borrador → QA → una sola pausa humana → deploy Hostinger/VPS.

**El contrato ya existe**: `cliente.config.json` (referencia: karla-duarte-cirujana) con slug, nicho, cifras_reales, hallazgos[{icono,titulo,detalle,evidencia,solucion}], paleta, gancho, competidores, tiers, pendientes. **Lo que falta** (confirmado en plan-whitelabel.md): los templates parametrizados — hoy cada landing/análisis se clona de Karla o Vive Mar a mano.

**Huecos técnicos detectados**: LinkedIn y YouTube sin extractor en `/chamba` (solo `harvest-social.js` toca LinkedIn); FB sin sesión devuelve vacío; los scripts de `.tools/` están hardcodeados por cliente; no hay documento propio de "inventario de activos" en `/chamba` (solo Cisne Negro lo tiene).

**⚠️ Seguridad (resolver antes de todo):** credenciales en texto plano en `.tools/subir-media.py`, `.tools/build-deploy.sh`, `.tools/deploy-mcp.py` y `yolo-alvarado/runtime/admin-credentials.json`. Rotar claves y verificar `.gitignore`.

## 2 · Taxonomía de nichos (derivada de los clientes reales)

| Nicho | Clientes que lo prueban | Caso de referencia (el "molde") |
|---|---|---|
| **Inmobiliaria / broker** (el más fuerte: 13 clientes) | Vivemar, Zamna, Valmadero, Frank, Katya, Suemi, Ivy, KLH, Laura Luna, Ocean, Tania, Mónica, Provisa | Zamna (cadena completa + estrategia Q4) y Vivemar (canónico Astro+catálogo) |
| **Salud / especialistas** | Karla Duarte, Fabiola (psicóloga) | Karla (config de referencia, bilingüe, turismo médico) |
| **Restaurante / bar / cervecería** | Cisne Negro, Malandra, Caimán Tugurio, (MenuVibes) | Cisne Negro (scraping 4 fuentes + estrategia + gamificación) |
| **Belleza / estética** | Mystic Nails, Blooming, Emir (fit) | Mystic (FODA + tiers ticket medio) |
| **Consultor / conferencista / marca personal** | José Fuentes, Mario Villanueva | José Fuentes (análisis basado en evidencia S01-S07, el estándar de rigor) |
| **Creador / músico / podcast** | Gaby de la Mora, Ieoushua, Los HDP, Hope Paoo, Berova | Gaby (flujo /chamba limpio con Nimble) + HDP (YouTube) |
| **Comercio / producto artesanal** | Garvi/Turquesa, Yolo, Diana Velas, Atelier Noisette | Garvi (catálogo Meta/WhatsApp + embudo) |
| **B2B / industrial** | Resortes Momo, Áurea, Viva Match, The Close Factory | Momo (SEO/GEO B2B 80+ fuentes) y Provisa (formato B2B) |

## 3 · El sistema de templates (lo que vamos a construir)

Por cada nicho, un paquete en `playbook-mvp/templates/<nicho>/`:

```
templates/<nicho>/
  nicho.config.json      ← el ADN del nicho (ver abajo)
  landing.template.html  ← secciones del molde con tokens {{marca}} {{paleta.primario}} {{fichas}}
  analisis.template.html ← el interactivo (hero, contadores, fugas-acordeón, antes/ahora, benchmark, 3 tiers)
  avatares.md            ← 2-3 buyer personas del nicho (de los análisis reales: Fabiola, Valmadero…)
  outreach.template.md   ← cadencia 14 días adaptada al canal dominante del nicho
```

**`nicho.config.json` — el ADN que tropicaliza:**
```jsonc
{
  "nicho": "inmobiliaria",
  "fugas_tipicas": ["linktree_rentado", "wa_sin_texto", "sin_gbp", "marca_partida", "catalogo_pdf", "sin_paginas_zona"],
  "fuentes_prioritarias": ["instagram", "google_maps", "facebook", "sitio_web", "youtube"],
  "benchmark_queries": ["inmobiliaria {ciudad}", "broker {zona} departamentos"],
  "secciones_landing": ["hero", "propuesta_valor", "catalogo_filtros", "zonas_seo", "prueba_social", "sobre_mi", "faq", "cta"],
  "pilares_contenido": ["propiedades", "zona/lifestyle", "educación compra", "detrás de cámara"],
  "tiers_mxn": [2500, 4900, 8900],
  "avatares": ["extranjero-inversionista", "familia-local", "inversionista-patrimonial"],
  "kpis": ["leads_wa", "visitas_agendadas", "tiempo_respuesta"]
}
```

El render es determinista: `nicho.config.json` + `cliente.config.json` → script `render.py` (stdlib, estilo captura.py) produce `sitio/index.html` y `sitio/analisis/index.html`. El LLM solo escribe lo que es juicio (copy, gancho, hallazgos); la estructura sale del template. Adiós a clonar a Karla.

**Prioridad de construcción** (por volumen de clientes y demanda AgenticOS): 1 inmobiliaria → 2 salud → 3 restaurante → 4 marca personal/consultor → 5 creador → 6 belleza → 7 comercio → 8 B2B.

## 4 · El "squad" formalizado para AgenticOS (contrato R5 de PLAN_MISIONES)

`/chamba` ES el workflow del squad de análisis y marketing. Para las misiones solo cambia el envoltorio:

- **Entrada**: respuestas del survey (M-CUR-1) + URLs de web/redes del usuario (las mismas que hoy le pasas a /chamba a mano).
- **Proceso**: pasos 0-2 de /chamba (captura + fugas + benchmark + gancho). Los pasos 3-8 (landing/outreach/deploy) NO corren en el flujo de misiones — son upsell (tier DWY/DFY o misión N4 white-label).
- **Salida → bóveda** (`analisis/v1`): un `analisis.json` = `cliente.config.json` extendido con `nicho_detectado`, `avatar_probable`, `fugas[]` (mapeadas a los gaps del catálogo: linktree/wa_sin_texto→gap-001·007, sin_gbp/invisible→gap-005, catalogo_pdf→gap-004…), `inventario_activos[]` (nuevo: la tabla por fuente que hoy solo Cisne Negro tiene) y `cifras_reales{}`.
- **Mapeo fugas→gaps**: así el motor de misiones (PLAN_MISIONES §4) consume directo el análisis: fuga verificada = señal de `regla_deteccion` con evidencia.
- La **autoevaluación del usuario** (wf-n2-006 "Análisis de presencia digital" del catálogo) es la versión self-serve: mismo template de análisis, sin tiers de venta.

## 5 · SPECs

- **TPL-01** Todo template nace de un caso real probado (la tabla §2); nada se diseña en el vacío.
- **TPL-02** `render.py` es determinista: mismo config ⇒ mismo HTML; el LLM nunca toca la estructura.
- **TPL-03** Las fugas de `nicho.config.json` referencian gaps del catálogo AgenticOS (`gap-001…007`) para que el análisis alimente misiones.
- **TPL-04** Reglas /chamba se heredan: solo material público, `[PENDIENTE]` en vez de inventar, publicar requiere "sí", mensajes nunca se envían solos.
- **TPL-05** Los templates se publican también como **activos del catálogo** (tipo `activo`, plan premium) — el Marketplace los muestra por nicho.
- **TPL-06** Cada template incluye su versión bilingüe opcional (patrón `data-en` de Karla) para nichos turísticos.

## 6 · Fases

| Fase | Entregable | Insumo |
|---|---|---|
| T0 | **Seguridad**: rotar credenciales de `.tools/` y yolo-alvarado, limpiar git | hallazgo §1 |
| T1 | Esquemas `nicho.config.json` + `analisis.json` (extensión de cliente.config) + mapeo fugas→gaps | listo en este plan |
| T2 | Template **inmobiliaria** completo (de Zamna/Vivemar) + `render.py` + prueba con 1 cliente existente regenerado | §3 |
| T3 | Templates salud (Karla) + restaurante (Cisne Negro) + marca personal (José Fuentes) | §3 |
| T4 | Adaptador squad→bóveda: /chamba pasos 0-2 como workflow invocable por el orquestador, salida `analisis/v1` por user_id | §4 + MCP (ARQ) |
| T5 | Extractores faltantes: LinkedIn + YouTube en captura.py; inventario_activos como salida estándar | huecos §1 |
| T6 | Templates restantes (creador, belleza, comercio, B2B) + fichas `activo` en el catálogo + avatares.md por nicho | §2 |

## 7 · Mejores ejemplos para arrancar (rutas verificadas)

- Config de referencia: `karla-duarte-cirujana/cliente.config.json`
- Análisis interactivo: `gaby-de-la-mora/sitio/analisis/index.html`, `grupo-zamna-realty/sitio/analisis/index.html`
- Análisis con evidencia (el estándar): `jose-fuentes-baldwin/docs/analisis-digital.md`
- Estrategia marketing: `grupo-zamna-realty/docs/marketing-2026-q4/`, `yolo-alvarado/docs/estrategia-marketing-90-dias.md`
- Embudo completo: `cisne-negro-cerveceria/estrategia-contenido/10-plan-embudo-omnicanal.md`, `turquesa-importaciones/docs/embudo.md`
- Buyer personas: `analisis-fabiola/buyer-personas.md`
- Captura: `~/.claude/skills/chamba/scripts/captura.py` · Playbook: `playbook-mvp/plan-whitelabel.md`
