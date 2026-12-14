# Sites Framework

Framework white label para agentes y equipos. Reúne investigación con evidencia, diagnóstico, estrategia, matrices de contenido, landing pages, CMS, conocimiento y entrega verificable. Los ejemplos son ficticios y no requiere acceso al workspace de origen.

**Versión 1.0.0 · Python 3.11+ para el núcleo · Sin dependencias Python externas.**

## Empezar en cinco comandos

```sh
python3 scripts/framework.py doctor
python3 scripts/framework.py init --config examples/studio/project.json --output projects/mi-estudio
python3 scripts/framework.py validate projects/mi-estudio
python3 scripts/framework.py matrix projects/mi-estudio --format xlsx
python3 -m http.server 8080 --directory projects/mi-estudio/site --bind 127.0.0.1
```

Abrir `http://127.0.0.1:8080`. También hay ejemplos `real-estate` y `bakery`. Ver [inicio rápido](docs/QUICKSTART.md), [catálogo navegable](index.html) y [arquitectura](docs/ARCHITECTURE.md).

## Usarlo con Hermes

Clonar o extraer este repositorio y pedir al agente:

> Lee AGENTS.md y skills/operar-framework/SKILL.md de este clon. Usa el framework para crear un proyecto de demostración a partir de examples/studio/project.json. Valida los datos, genera la landing y el análisis, exporta la matriz a Excel y entrega evidencias. Trabaja en una carpeta nueva y no publiques.

Opcionalmente instalarlo como perfil separado:

```sh
hermes profile install . --name sites-framework --alias
```

Este comando se ejecuta deliberadamente en el entorno de destino. No inicia un gateway ni configura proveedores por sí solo. La guía incluye instalación desde Git y adaptación a Codex/Claude: [instalación para agentes](docs/AGENT-INSTALL.md).

El instalador propio permite inspeccionar qué se copiará antes de hacerlo:

```sh
python3 scripts/install_agent.py --agent hermes --dest ../perfil-sites
# Agregar --install para crear esa carpeta nueva sin sobrescribir.
```

Las skills son canónicas en `skills/`. Los adaptadores conservan el contexto requerido en el paquete; no dependen de enlaces a la máquina de origen.

## Qué incluye

| Capa | Contenido |
|---|---|
| Skills | 13 habilidades: coordinación, inventario, investigación, diagnóstico, oferta, contenido, diseño, construcción, CMS, agentes, medición, QA y empaquetado. |
| Workflows | Ciclo completo y 12 procedimientos especializados con entradas, salidas y aceptación. |
| Plantillas | Brief, evidencia, benchmark, análisis, oferta, matrices, medios, agentes, QA y entrega. |
| Conocimiento | Patrones y lecciones técnicas/comerciales destilados de 79 carpetas fuente, con procedencia anonimizada. |
| Starters ejecutables | Static, Astro/PHP, Node editorial y Python CMS. Cada uno tiene README y pruebas propias. |
| Módulos opcionales | Siete recetas: multitenant, comercio, formación, mediahub, voz, CRM y narrativa visual. Son contratos y procedimientos; no aplicaciones externas conectadas. |
| Herramientas | Generación, validación, matrices CSV/XLSX/HTML, auditoría, instalador y ZIP con manifiesto verificable. |

## Seleccionar una base

`python3 scripts/framework.py list` muestra el catálogo. Primero revisar nicho, oferta y conversión. Reutilizar la base del mismo nicho cuando exista; para un nicho nuevo, investigar referencias actuales y registrar la decisión. Las variantes de marca viven en configuración y contenido.

```sh
python3 scripts/framework.py init --config examples/real-estate/project.json --starter astro-php --output projects/propiedades
python3 scripts/framework.py init --config examples/studio/project.json --starter node-editorial --output projects/editorial
python3 scripts/framework.py init --config examples/studio/project.json --starter python-cms --output projects/catalogo
```

Leer `site/README.md` del proyecto creado para arrancar el CMS. Astro necesita Node y PHP; los otros starters documentan sus runtimes. `init` copia/configura fuentes, no instala dependencias ni habilita servicios.

## Personalizar la marca

- `framework.config.example.json`: preferencias de agencia y reglas. No se aplica implícitamente.
- `project.json`: identidad, nicho, idioma, moneda, zona horaria, oferta, contacto, conversión y base.
- `sources.json`: evidencia con fecha, estado y limitaciones.
- `content.csv`: piezas con audiencia, pilar, formato, canal, CTA, responsable, estado, fuentes y KPI.

Los esquemas están en `schemas/`. Tras editar un proyecto estático, ejecutar `validate` y `render`. Los CMS usan su propio ciclo editorial; las modificaciones posteriores del CMS no se sobrescriben reimportando automáticamente project.json.

## Verificar y distribuir

```sh
python3 -m unittest discover -s tests -v
python3 scripts/framework.py audit . --distribution
python3 scripts/framework.py pack --output release
python3 scripts/framework.py verify release/sites-framework-1.0.0.zip
```

La documentación de cada starter contiene sus pruebas adicionales. [VALIDATION.md](docs/VALIDATION.md) registra lo ejecutado y sus límites. [RELEASE.md](docs/RELEASE.md) explica cómo preparar un remoto, clonar y actualizar.

El empaquetado excluye clientes, credenciales, sesiones, datos de ejecución, dependencias y proyectos generados. Rechaza symlinks, verifica hashes y genera un ZIP reproducible. La auditoría automática complementa la revisión humana de datos y derechos.

## Límites explícitos

Los formularios estáticos preparan mensajes; abrir WhatsApp no confirma envío ni venta. Los CMS incluidos son bases de desarrollo, con requisitos de despliegue propios. Pagos, inventario transaccional, voz, proveedores IA y publicación en redes requieren sus integraciones y validaciones específicas. `noindex` no protege información privada.

No se transfieren cuentas, credenciales, permisos ni autorizaciones históricas. Publicar, desplegar, enviar mensajes o hacer push requiere autorización explícita para el destino. Revisar [procedencia](docs/PROVENANCE.md), [licencia](LICENSE) y [avisos de terceros](THIRD_PARTY_NOTICES.md) antes de redistribuir.
