# Skills, herramientas y workflows

## Qué empaquetar

El producto debe distribuir instrucciones propias, contratos, validadores, generadores, pruebas y ejemplos ficticios. Las herramientas de Codex, plugins, cuentas SaaS, sesiones, llaveros y suscripciones pertenecen al entorno del operador. La instalación de una skill no concede acceso ni presupuesto.

El inventario local detectó 23 entradas `*/SKILL.md` en `.codex/skills` y 430 en `.agents/skills`; son conteos de archivos por raíz, con posibles nombres repetidos, y no incluyen todo el caché de plugins ni skills anidadas. El CSV conserva cada ruta y su procedencia. Solo se leyó en profundidad el conjunto relevante para esta arquitectura, especialmente las 13 skills canónicas del framework. No se recomienda entregar cientos de skills sin seleccionar ni evaluar.

## Las 13 skills que ya forman el núcleo

| Skill | Resultado que debe asegurar | Mejora propuesta |
|---|---|---|
| operar-framework | Selección y coordinación de trabajo | Resolver capacidades, versiones y permisos desde un registro |
| inventario-y-base | Base por nicho y conversión | Reconciliar catálogo y source-of-truth por variante |
| investigacion-con-evidencia | Fuentes, hechos y cobertura | Schema de afirmaciones, contradicciones y caducidad |
| diagnostico-y-benchmark | Fricción y prioridad verificables | Generar tablero/anexo desde la misma fuente |
| estrategia-y-oferta | Oferta, recorrido y prioridades | Separar oferta comercial de módulos técnicamente disponibles |
| sistema-de-contenido | Matriz editorial exportable | Vincular briefs, assets, variantes y resultados |
| direccion-visual | Tokens, componentes y estados | Tres niveles de marca: producto/agencia/negocio |
| construir-landing | Sitio reproducible | Renderers por vertical y comprobación de identidad |
| cms-y-medios | Ciclo editorial y biblioteca | Contrato común, adaptadores y pruebas de privacidad |
| agentes-de-marca | Conocimiento, herramientas y evaluaciones | Scope por tenant, coste y efectos externos explícitos |
| conversion-y-medicion | Eventos y denominadores | Catálogo de métricas y separación demo/real |
| qa-y-entrega | Evidencia y handoff | Criterios por módulo, artefacto, migración y entorno |
| empaquetar-whitelabel | Release reproducible | Licencias, SBOM, compatibilidad y actualizador |

Añadir seis procedimientos propios, pequeños y evaluables: `fabricar-artefactos`, `operar-gastronomia`, `onboarding-agencia`, `aislar-tenants`, `actualizar-y-restaurar` y `operar-conectores`. Mantener una única fuente canónica de instrucciones; los adaptadores Codex/Hermes/Claude instalan versiones fijadas con manifiesto.

## Skills externas: uso selectivo

| Familia | Ejemplos disponibles/revisados | Uso apropiado |
|---|---|---|
| Ingeniería de requisitos | code-to-prd, api-design-reviewer, database-schema-designer | Extraer comportamiento y revisar contratos |
| Investigación/producto | business-context, customer-needs, competitor-analysis, content-strategy | Brief, oportunidades y estrategia con fuentes |
| Comunicación | copywriting, copy-editing, content-humanizer, contract-and-proposal-writer | Redacción bajo los datos y alcance del proyecto |
| Diseño | epic-design, apple-hig-expert, a11y-audit, skills de Figma | Técnicas específicas; no imponer animación a toda pantalla |
| Verificación | code-reviewer, api-test-suite-builder, adversarial-reviewer | Revisiones según riesgo y cambio |
| Agentes | agent-workflow-designer, agent-protocol, skills de ElevenLabs | Diseñar capacidades, evaluación e integración opcional |
| Integraciones | composio-cli, Hostinger, Drive, Canva, Metricool | Actuar solo con conexión y efecto autorizado |

La presencia del nombre no demuestra calidad, uso histórico ni licencia para redistribuirlo. El framework debe expresar su procedimiento original y referenciar instalaciones opcionales. La skill `landing-inventory-first` del workspace mantiene prioridad al crear nuevas landings; el análisis presente no creó ninguna.

## Herramientas por trabajo

| Trabajo | Base local / disponible | Adaptadores opcionales | Decisión de producto |
|---|---|---|---|
| Contexto y código | rg, Python, Node, Git, shell | Codex/Hermes/Claude | Núcleo local reproducible |
| Investigación | Archivos y búsqueda web | Apify por acceso propio, conectores autorizados | Evidencia con URL/fecha/cobertura; coste controlado |
| Diseño | Tokens y HTML | Figma, Stitch | Exportar contrato visual; conservar fuente editable |
| Imágenes | Medios autorizados y transformaciones locales | imagegen, Higgsfield, ComfyUI | Generación opcional; procedencia y revisión |
| Audio/video | FFmpeg/ffprobe | ElevenLabs, Higgsfield, HeyGen, vidIQ | Jobs y archivos exportables, no dependencia para operar pedidos |
| Documentos | Markdown/HTML/CSV/JSON | PDF, XLSX, Canva, Drive | Una fuente por contenido; varias representaciones |
| QA visual | Tests existentes, navegador | Chrome DevTools / CUA | Evidencia por tamaño y flujo; no transferir sesiones |
| Automatización SaaS | Composio CLI local 0.6.6 detectada | Hosted Composio cuando haga falta | Adaptador con schemas, scopes y verificación de resultados |
| Publicación social | Calendario y briefs locales | Metricool/servicios con permiso | Redactar, aprobar y publicar son estados separados |
| Hosting | Docker y configuración propia | Hostinger, Sites, Base44 según producto | Contrato de deploy; nunca asumir que todas las APIs son intercambiables |
| Agentes de negocio | Contrato + knowledge + evaluaciones | Hermes, OpenAI, ElevenLabs voz | Scope reducido y métricas de coste/calidad |

Los tools de Figma, Stitch, Canva, Hostinger, Sites, Base44, ComfyUI, Higgsfield, ElevenLabs, vidIQ, Metricool, Drive, Composio y Hermes estaban expuestos en esta sesión. No se verificó autenticación, cuota, derechos o salud de cada proveedor. Python, Node, npm, PHP, Git, Hermes, Composio, FFmpeg, ffprobe, Docker, Poppler y Pandoc se detectaron en PATH; eso no prueba que Docker esté activo ni que un proveedor esté conectado.

En terminal, usar Composio CLI para acciones y automatizaciones de Composio; hosted es alternativa cuando la CLI no cubra la capacidad o el usuario lo pida. Tras un timeout de escritura no repetir por otra superficie: consultar el resultado usando su ID/idempotency key.

## Contrato de una herramienta

Registrar `capability_id`, provider, versión de adaptador, inputs/outputs, modo local/external, cuenta o secret reference, scopes, presupuesto, timeout, estrategia de idempotencia, comprobación posterior y estado (`available`, `configured`, `verified`, `degraded`). Ninguna key viaja en `project.json` o el paquete.

Un conector puede estar disponible para el operador de Softvibes y ausente para la agencia receptora. La UI debe explicar “conectar proveedor” y ofrecer el flujo local cuando exista. El contrato define la capacidad; no ata toda la aplicación a una herramienta de esta sesión.

## Workflows del producto

| Flujo | Entrada → salida | Condición de aceptación |
|---|---|---|
| W01 Discovery | Brief + fuentes → conocimiento + diagnóstico + backlog | Hechos centrales trazables y desconocidos visibles |
| W02 Diseño/oferta | Diagnóstico → propuesta + tokens + copy + plan | Alcance, conversión, marca y módulos coherentes |
| W03 Factory | Config + módulos → 33 familias seleccionadas + portal | Fuentes editables, manifest y sin identidad heredada |
| W04 Editorial | Brief + medios → borrador + preview + publicación autorizada | Conflictos, permisos y derechos comprobados |
| W05 Pedidos | Catálogo vigente → quote → order → pago → entrega | Invariantes de importe, stock, idempotencia y roles |
| W06 Retención | Evento elegible → ledger/recompensa → encuesta | Sin duplicados, reversos correctos y consentimiento |
| W07 Contenido | Fuente → matriz → variantes → revisión → canal | La publicación externa requiere permiso y receipt |
| W08 Handoff | QA + alcance → manual + capacitación + aceptación | Otra persona puede operar y restaurar |
| W09 Release | Versiones + migraciones → paquete → ensayo → destino | Compatibilidad, respaldo, verificación y reversión |
| W10 Agency onboarding | Agencia + brand + licencia → workspace propio | Dos clientes aislados y sin credenciales heredadas |
| W11 Cloud onboarding | Plan + organización → tenant + dominio + capacidades | Provisión idempotente, acceso y facturación separados |
| W12 Mejora mensual | Datos operativos → KPIs → hipótesis → experimento | Denominadores, baseline, responsable y resultado medible |

Cada flujo debe poder pausarse y reanudarse. Los pasos deterministas corren como scripts; las tareas de interpretación pueden usar un agente; los puntos de aprobación corresponden a efectos externos o decisiones reales. No convertir cada paso en un agente independiente ni asumir autorización para delegar. La configuración de ejecución debe respetar la política del entorno.

## Resolver divergencias del ecosistema

1. El inventario y la base elegida viven en un solo registro; las páginas catálogo se generan.
2. La política vigente prioriza reutilizar el mismo nicho. La exigencia histórica de Envato para todo create/adapt debe corregirse al integrar Specialist.
3. Los handoffs transfieren estrategia/evidencia. La autorización se consulta en un registro separado con acción, destino, alcance y vigencia; no se inventa ni se borra una autorización válida por cambiar de herramienta.
4. Softvibes SER es identidad de Softvibes. Una agencia white label aporta su propio perfil; no hereda automáticamente tarifas, contactos o afirmaciones de esa identidad.
5. No empacar todos los repositorios externos del workspace. Conservar referencias, licencias aplicables y piezas seleccionadas después de revisión.
