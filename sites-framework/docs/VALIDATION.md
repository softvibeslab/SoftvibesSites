# Validación de la distribución

Fecha: 2026-12-14. Núcleo probado con Python 3.14.7.

## Evidencia ejecutada

`python3 -B -m unittest discover -s tests -v`: 39 pruebas aprobadas durante la revisión del framework. Cubren contratos, creación de ejemplos, exportación CSV/XLSX/HTML, aislamiento de destinos, integridad y extracción del ZIP, rutas/symlinks e instalación de adaptadores.

`python3 scripts/framework.py doctor` detectó los requisitos del núcleo y las herramientas opcionales locales. Su presencia no confirma autenticación, conexión ni disponibilidad de un proveedor.

El empaquetado se verifica mediante `python3 scripts/framework.py verify RUTA_ZIP`. Para una release, extraer además en una ruta temporal y generar/validar un ejemplo sin depender del workspace de origen.

## Límites

Las pruebas del núcleo no sustituyen las de cada starter, una auditoría visual, pruebas de carga, revisión de derechos ni activación de integraciones. Los siete módulos opcionales siguen siendo recetas. No se realizaron cobros, mensajes ni despliegues mediante esta validación.

## Comandos reproducibles

```sh
python3 -B -m unittest discover -s tests -v
python3 -B scripts/check_docs.py
python3 scripts/framework.py audit . --distribution
python3 scripts/framework.py pack --output release
python3 scripts/framework.py verify release/sites-framework-1.0.0.zip
```
