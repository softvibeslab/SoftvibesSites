# Inicio rápido

Requisito del núcleo: Python 3.11 o posterior. No instala paquetes ni necesita cuentas externas.

Desde la raíz del clon:

```sh
python3 scripts/framework.py doctor
python3 scripts/framework.py list
python3 scripts/framework.py init --config examples/studio/project.json --output projects/mi-estudio
python3 scripts/framework.py validate projects/mi-estudio
python3 scripts/framework.py matrix projects/mi-estudio --format xlsx
python3 scripts/framework.py matrix projects/mi-estudio --format html
python3 -m http.server 8080 --directory projects/mi-estudio/site --bind 127.0.0.1
```

Abrir `http://127.0.0.1:8080`. El servidor expone únicamente el sitio generado. El análisis de ejemplo está en `/analisis/`; la matriz queda en `projects/mi-estudio/exports/`.

Para personalizar, editar `project.json`, `sources.json` y `content.csv` del proyecto generado. Después ejecutar `validate` y `render`. `render` reemplaza solo los archivos públicos generados del starter estático: mantener los cambios de contenido en la configuración, no en el HTML de salida.

```sh
python3 scripts/framework.py render projects/mi-estudio
python3 scripts/framework.py audit projects/mi-estudio
```

`init` rechaza destinos existentes. Para otro proyecto usar otra carpeta. Los datos de ejemplo siempre se identifican como demostración.

## Elegir CMS

```sh
python3 scripts/framework.py init --config examples/studio/project.json --starter node-editorial --output projects/editorial
python3 scripts/framework.py init --config examples/studio/project.json --starter python-cms --output projects/catalogo
python3 scripts/framework.py init --config examples/restaurant/project.json --starter gastronomy --output projects/restaurante
python3 scripts/framework.py init --config examples/real-estate/project.json --starter astro-php --output projects/inmobiliaria
```

`gastronomy` no es un CMS: deja la marca, el expediente de onboarding y las plantillas de menú. Después leer el README de `site/` en el proyecto creado. Cada CMS tiene runtime, almacenamiento, instalación y pruebas propios. La CLI no inicia servidores, instala dependencias ni configura credenciales al crear el proyecto. Astro aplica su configurador con Node; los starters editoriales importan la configuración inicial según su README.

## Contratos y alcance

- Los JSON Schemas están en `schemas/`. La CLI implementa los términos usados por esos esquemas más comprobaciones semánticas; no es un motor JSON Schema general.
- Las referencias `source_ids` deben existir. Los hechos observados/declarados requieren evidencia.
- `content.csv` usa el encabezado exacto de la plantilla; múltiples fuentes se separan con `;`.
- XLSX usa celdas de texto y CSV exportado neutraliza entradas interpretables como fórmulas.
- El formulario estático prepara un mensaje. No almacena datos ni acredita envío/recepción.
- `framework.config.example.json` documenta preferencias de agencia; `init` recibe explícitamente el archivo del proyecto y no aplica configuración oculta.
