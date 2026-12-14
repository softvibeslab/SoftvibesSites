# Adaptador Hermes

La raíz contiene `distribution.yaml`, `SOUL.md` y las 13 skills canónicas. El manifiesto declara todos los directorios de contexto/código que necesitan sus referencias; no declara `workspace`, memoria, sesiones ni secretos.

Desde un clon limpio, Hermes con soporte para distribuciones admite:

```sh
hermes profile install /ruta/al/clon --name sites-framework --alias
```

El comando instala un perfil con nombre y solicita un alias de shell. El comportamiento y los flags se verificaron leyendo `hermes_cli/profile_distribution.py` y `hermes_cli/subcommands/profile.py`; no se ejecutó una instalación en el perfil personal. No usar `--force` para mezclarlo con un perfil existente.

Para revisar un staging sin invocar Hermes:

```sh
python3 scripts/install_agent.py --agent hermes --dest /ruta/fisica/perfil-nuevo
python3 scripts/install_agent.py --agent hermes --dest /ruta/fisica/perfil-nuevo --install
```

El primer comando no escribe. El segundo crea el contenido del perfil en un directorio nuevo; no registra perfiles, crea aliases ni configura un modelo/proveedor. Para registro gestionado por Hermes, usar el comando nativo anterior.

Consultar [guía completa](../../docs/AGENT-INSTALL.md). La copia usa la lista permitida de la release; el comando nativo debe ejecutarse sobre un clon limpio, sin dependencias/builds o datos añadidos dentro de directorios distribuidos.
