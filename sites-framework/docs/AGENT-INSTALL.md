# Instalación para agentes

La distribución puede operar desde el clon o instalarse como bundle autocontenido. El instalador local requiere Python y no necesita red. Siempre usa un destino explícito; sin `--install` no crea archivos ni directorios.

## Elegir destino

| Agente | Significado de `--dest DIR` | Resultado |
|---|---|---|
| Hermes | Raíz exacta de un perfil nuevo | SOUL, manifiesto, skills y contexto en DIR |
| Codex | Carpeta contenedora de skills | DIR/sites-framework con launcher y bundle |
| Claude | Carpeta contenedora de skills | DIR/sites-framework con launcher y bundle |

Usar rutas físicas: se rechazan symlinks de fuente, destino y archivos. Si el sistema ofrece un alias como `/tmp`, resolverlo antes y usar su ruta física. El destino final no puede existir ni solaparse con el repositorio fuente. Una carpeta contenedora existente de Codex/Claude puede usarse si `sites-framework` no existe.

## Vista previa e instalación local

Desde la raíz del clon:

```sh
python3 scripts/install_agent.py --agent codex --dest /ruta/fisica/skills
python3 scripts/install_agent.py --agent codex --dest /ruta/fisica/skills --install
```

Cambiar `codex` por `claude` o `hermes` según la tabla. El JSON de salida indica modo, destino, cantidad de archivos y entrada. El instalador comparte `distribution_files()` con la CLI: no copia todo el workspace ni incluye archivos privados, dependencias o builds excluidos.

La instalación crea archivos exclusivos y nunca sobrescribe. Si falla durante la copia, conserva el directorio parcial para inspección y rechaza un reintento sobre él; elegir un destino nuevo o retirar manualmente el parcial después de revisarlo. No borra instalaciones automáticamente.

Para Codex y Claude, seleccionar un directorio que el runtime concreto reconozca para skills. Invocar `$sites-framework` o abrir su `SKILL.md`. El launcher carga operar-framework y las skills hijas; la autodetección exacta depende del entorno. No se ha ejecutado una sesión de estos agentes como parte de la verificación de archivos.

## Perfil Hermes gestionado por Hermes

Sobre un clon limpio o el ZIP extraído, usar:

```sh
hermes profile install /ruta/al/clon --name sites-framework --alias
```

`SOURCE` puede ser una ruta local con `distribution.yaml` o un repositorio Git compatible. `--name` fija el nombre y `--alias` solicita wrapper de shell. No añadir `--force` sobre perfiles existentes para esta instalación. El comando nativo puede solicitar confirmación del manifiesto.

Estos argumentos y el formato se comprobaron leyendo las implementaciones locales `hermes_cli/subcommands/profile.py` y `hermes_cli/profile_distribution.py`. También se consultó `hermes profile install --help`; no se instaló ni modificó ningún perfil personal durante la construcción del paquete. Verificar que la versión de destino incluya el subcomando si usa otra distribución de Hermes.

El manifiesto incluye scripts, esquemas, plantillas, workflows, conocimiento, registro, starters, módulos, ejemplos, skills, docs y archivos de entrada. `workspace` está excluido porque Hermes lo considera propiedad del usuario; tampoco se distribuyen memoria, sesiones, credenciales ni estado privado. Usar un clon limpio para el instalador nativo: su allowlist opera por directorios y no debe recibir una copia de trabajo con datos o builds añadidos dentro de ellos.

El instalador Python con `--agent hermes` prepara el contenido, pero no registra el perfil, no crea alias y no configura el runtime. La instalación nativa es la ruta para esas operaciones gestionadas.

## Después de copiar

1. Leer el README del bundle y ejecutar `python3 scripts/framework.py doctor` desde su raíz.
2. Generar un ejemplo ficticio en un directorio separado y ejecutar validate/render/matrix según el README.
3. Confirmar que las referencias desde las skills resuelvan dentro del bundle.
4. Configurar modelo, cuentas y conectores en el entorno de destino solo cuando el trabajo los necesite.

Las pruebas del instalador usan directorios temporales y perfiles ficticios. Verifican dry-run, no overwrite, rechazo de symlinks, copia de allowlist, aislamiento y resolución de referencias. Eso acredita portabilidad de archivos, no una conexión de proveedor o servicio externo.
