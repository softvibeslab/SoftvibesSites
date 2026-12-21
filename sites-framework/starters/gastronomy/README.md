# Starter de gastronomía

Base para un restaurante con una instancia por marca: sedes, menú, precios en pesos enteros y expediente de onboarding. No es un SaaS multiempresa. No instala dependencias ni arranca un servicio.

## Qué genera `init`

Al crear un proyecto con `--starter gastronomy`, la CLI copia este directorio a `site/` y deja en la raíz del proyecto:

- `brand.json`: nombre, colores, logo, textos y contacto. El runtime lee eso; no hace falta editar código para cambiar la marca.
- `onboarding.json`: fases F0–F8, fase actual y compuertas G1–G6 con quién aprueba.
- `intake/`: plantillas CSV y esquemas. `intake/ejemplo/` es un restaurante ficticio para probar el dry-run.

El motor que sirve el menú, los pedidos y la administración es el runtime de restaurante del workspace (`que-huevos/app`). La marca de cada cliente está en `brand.json`. Este starter prepara el expediente; no copia la base ni los precios de otro cliente.

## Arranque local del motor

Desde una copia del runtime, con el `brand.json` y el `seed.json` de este proyecto:

```sh
cd que-huevos
sh scripts/start.sh
```

Para un cliente nuevo, apunta el proceso a un directorio de datos vacío y a su propio seed. El primer arranque en demo crea cuentas locales fuera del repositorio.

## Intake

Los CSV usan precio entero en pesos MXN (`145` son $145, no centavos). Las opciones van en la columna `opciones`:

```text
salsa:0:1:verde=Verde=0|roja=Roja=15
```

Eso es un grupo opcional (`min` 0, `max` 1) con dos opciones. El extra también es un entero en pesos.

La vista previa no escribe nada:

```sh
python3 scripts/import_intake.py --intake intake/ejemplo
```

Aplicar a un `seed.json` nuevo exige una línea previa en la bitácora (`--grant`) y consume esa autorización una sola vez. Los productos quedan en borrador y con precio sin verificar.

Publicar, importar a una base, cambiar un precio vigente, enviar un mensaje o apuntar un dominio son acciones distintas. Cada una necesita su propia autorización, con persona, momento, acción y destino.
