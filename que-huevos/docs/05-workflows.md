# Workflows, skills y herramientas aplicadas

## Flujo repetible de entrega

| Paso | Entrada | Salida | Control |
|---|---|---|---|
| 1. Inventariar | Catálogo raíz y proyectos | Inventario de 81 entradas agrupadas, base elegida | Mismo subnicho, sin transferir datos |
| 2. Investigar | Seis enlaces del usuario y fuentes primarias relacionadas | 13 fuentes, originales, hashes y cobertura | Diferenciar acceso parcial, hechos y pendientes |
| 3. Normalizar | PDF/fuentes | 102 productos curados y 13 hechos | Sede, canal, fecha, precio y source_id |
| 4. Diseñar | Dos prioridades confirmadas | Tokens, rutas, componentes y recorridos | Restaurante y licencias separados |
| 5. Especificar | Hallazgos y reglas | Diez SPECS con aceptación | Madurez actual y activación separadas |
| 6. Implementar | Base técnica seleccionada | App local y datos propios | Backend transaccional, roles, sin secretos fuente |
| 7. Producir artefactos | Fuentes editables | Centro de entrega, matriz, manuales, presentaciones | Cada familia con ruta y estado |
| 8. Verificar | Código, documentos, paquete | Tests, QA, hashes y arranque limpio | No declarar pruebas no ejecutadas |
| 9. Entregar | ZIP y documentación | Revisión por el usuario | No publicar ni conectar cuentas automáticamente |
| 10. Activar | Datos aprobados + autorización específica | Release comercial posterior | Revisión de operación, privacidad, medios y proveedor |

## Skills utilizadas

- **landing-inventory-first**: regla obligatoria del workspace; elección de Chez Waffle por desayuno/brunch, comparación de candidatos y evidencia antes del diseño.
- **operar-framework**: localizar framework, distinguir herramientas ejecutables de recetas, aplicar contratos 1.0 a fuentes y matriz.
- **empaquetar-whitelabel**: separar el paquete genérico y el expediente de Qué Huevos, allowlist, manifest, hash y extracción limpia.
- **composio-cli**: descubrimiento y lectura pública de perfiles. Ninguna escritura SaaS ni envío de mensajes. Las herramientas que indicaron costo no se ejecutaron sin autorización.

No se copiaron las cientos de skills instaladas a este proyecto. El blueprint general inventaría el ecosistema; el piloto usa solo las capacidades pertinentes. No se desplegaron agentes ni se delegó trabajo a agentes secundarios.

## Herramientas y límites observados

| Herramienta | Uso en esta entrega | No implica |
|---|---|---|
| rg / Python / Git | Inventario, normalización, tests, generación y paquete | Modificar clientes fuente o sus dependencias |
| Composio CLI / KEENABLE | Lectura pública Instagram, TikTok, Facebook, YouTube y catálogo | Acceso autenticado a Insights, mensajes o inventario privado |
| Web / HTTP | Sitios, PDFs y metadatos públicos | Propiedad de los activos o permiso comercial |
| pdftotext / pdftoppm | Texto Playa y lectura visual de PDF Tulum rasterizado | Transcripción automática perfecta |
| CUA / Chrome nativo | Revisión del piloto y recorrido de pedido | Auditoría móvil completa, carga o producción |
| Sites Framework v1 | Validar config/fuentes y exportar CSV/XLSX/HTML | Que commerce/Agency/Cloud sean módulos activados por el framework |
| SQLite / unittest | Persistencia y pruebas temporales | Certificación de seguridad o capacidad de alta concurrencia |

TikTok se limita a información pública extraída; el video musical no se descargó ni se usó como banda sonora. No hay publicación en Meta, Metricool, Canva, Drive, Hostinger, correo o WhatsApp. No se utilizaron cuentas de otros clientes.

## Responsabilidad y evidencias

Negocio confirma información; contenido prepara borradores; owner aprueba; operación confirma reglas; ingeniería mantiene código y paquetes; QA comprueba aceptación. `registry/workflow-run.json` registra el estado de cada paso. `docs/qa.md` conserva resultados y limitaciones. Un paso con requisito pendiente no se marca como comercialmente activado.
