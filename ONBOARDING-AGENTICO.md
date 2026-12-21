# Onboarding agéntico

Cómo preparar un restaurante nuevo con el starter de gastronomía, el intake CSV y la bitácora de autorizaciones. Esto no publica, no despliega y no envía mensajes.

## 1. Crear el expediente

```sh
cd sites-framework
python3 scripts/framework.py init \
  --config examples/restaurant/project.json \
  --starter gastronomy \
  --output projects/casa-demo
python3 scripts/framework.py validate projects/casa-demo
```

Quedan `brand.json` (nombre, colores, logo, textos, contacto), `onboarding.json` (fases F0–F8, fase actual, compuertas G1–G6 y quién aprueba) e `intake/` con las plantillas. El ejemplo `examples/restaurant` es ficticio.

`onboarding.json` de un cliente real vive en su carpeta. El de Qué Huevos está en `que-huevos/onboarding.json`: el piloto ya está construido y las compuertas siguen en `pending` porque nadie las firmó dentro de este expediente.

## 2. Llenar el intake

Plantillas vacías en `que-huevos/intake/`. Un caso ficticio completo está en `que-huevos/intake/ejemplo/`. Los esquemas JSON están en `que-huevos/intake/schemas/`.

| Archivo | Qué lleva |
| --- | --- |
| `negocio.csv` | Nombre, slug, moneda, zona, cobertura del menú, contacto |
| `branding.csv` | Nombre visible, eslogan, logo y colores `#RRGGBB` |
| `sedes.csv` | Una sede por fila. Horario `todos=07:00-15:00` o `mon=07:00-15:00\|tue=08:00-14:00` |
| `categorias.csv` | Id estable, nombre y nombre en inglés |
| `productos.csv` | Id, sku o slug, sedes separadas por `\|`, precio entero en pesos MXN |

`145` en `precio_mxn` son 145 pesos. No se usan decimales. Las opciones van en una sola columna:

```text
salsa:0:1:verde=Verde=0|roja=Roja=15
```

Eso es el grupo `salsa`, mínimo 0, máximo 1, con dos opciones. El `15` también es pesos enteros.

Cada producto necesita `fuente` y `observado` (`AAAA-MM-DD`). Sin fuente no entra.

## 3. Vista previa

Desde `que-huevos/`:

```sh
python3 scripts/import_intake.py --intake intake/ejemplo
```

No escribe archivos. El reporte trae errores, advertencias, conteos y `prices_unverified`. Todo precio queda sin verificar. Si el reporte no está `ok`, no se aplica.

## 4. Aplicar con autorización

La bitácora es un JSONL que solo se agrega. Una autorización sirve una vez, para una acción y un destino.

```sh
python3 scripts/import_intake.py --grant \
  --authorizations /ruta/privada/autorizaciones.jsonl \
  --action import_production --destination intake --granted-by roger

python3 scripts/import_intake.py --intake intake/ejemplo --apply \
  --authorizations /ruta/privada/autorizaciones.jsonl \
  --authorization-id auth_... --destination intake \
  --output /ruta/privada/seed.json
```

Ese `seed.json` es un borrador. No es la base en producción. La ruta de la bitácora debe quedar fuera del repositorio.

Para cargar una instancia ya arrancada, el owner llama `POST /api/v1/admin/catalog/import` con `authorization_id` de `POST /api/v1/admin/authorizations`. Repetir la misma carga no duplica sedes, categorías ni productos: la llave es el id y, si falta, el sku o el slug. Lo importado nace en borrador, no disponible y con precio sin verificar. La carta pública no lo muestra hasta que se apruebe.

También existen `POST /api/v1/admin/branches` y `POST /api/v1/admin/categories`. Al crear un producto se puede mandar `branch_ids` para no abrirlo en todas las sedes.

## 5. Dos bitácoras, no una

Hay dos registros separados. Una autorización del archivo no autoriza una llamada a la API, ni al revés.

- **Archivo JSONL** (`--authorizations`): lo usa `--grant` y `--apply` para escribir un `seed.json`. No vive en el repositorio.
- **Tabla de la instancia** (`POST /api/v1/admin/authorizations`): la usa el runtime. Publicar (`POST /api/v1/cms/publish`) e importar el catálogo (`POST /api/v1/admin/catalog/import`) consumen una fila cuyo destino coincida (`cms:global:es`, `catalog`, …). Un cambio de precio se anota ahí, con la persona que lo hizo, no en el JSONL.

Acciones: `publish`, `import_production`, `price_change`, `send_message`, `point_domain`. Ninguno de los dos registros se edita ni se borra.

La marca del runtime sale de `que-huevos/app/config/brand.json` (y los datos operativos del seed). Otro cliente reemplaza ese archivo y su seed; no hace falta renombrar el código. Las variables de proceso `QH_*` siguen siendo secretos y configuración del proceso, no el nombre visible.

Qué Huevos se arranca igual:

```sh
cd que-huevos
sh scripts/start.sh
```
