# Repositorio, clonación y release

El repositorio fuente y el ZIP contienen el mismo conjunto distribuible. Los proyectos generados, datos locales, `private/` y `release/` quedan fuera de Git y del ZIP.

## Verificar y empaquetar

```sh
python3 -m unittest discover -s tests -v
python3 scripts/framework.py audit . --distribution
python3 scripts/framework.py pack --output release
python3 scripts/framework.py verify release/sites-framework-1.0.0.zip
```

El empaquetador usa rutas raíz y extensiones permitidas, excluye datos de ejecución, rechaza enlaces simbólicos y fija orden, timestamps y permisos del ZIP. El manifiesto incluye tamaño y SHA-256 por archivo. La suma externa verifica el ZIP completo. Un hash no sustituye confianza en el proveedor del archivo.

Antes de instalar un ZIP ajeno, verificar su origen y su integridad. `verify` comprueba rutas, duplicados, límites de tamaño, manifiesto y hashes sin extraer archivos.

## Subir el repositorio posteriormente

Elegir propietario, nombre, visibilidad y licencia de distribución. No publicar la carpeta del workspace padre. El destino debe ser únicamente este repositorio neutral.

```sh
# Ejecutar después de crear y autorizar el repositorio remoto correspondiente.
git remote add origin URL_DEL_REPOSITORIO
git push -u origin main
```

El ZIP es un artefacto de release, no necesita incluirse dentro del historial Git. Puede adjuntarse junto con su `.sha256` a una release autorizada.

En otra máquina:

```sh
git clone URL_DEL_REPOSITORIO sites-framework
cd sites-framework
python3 scripts/framework.py doctor
```

Seguir `docs/AGENT-INSTALL.md` para Hermes, Codex o Claude. Las conexiones y credenciales se configuran en el entorno destino.

## Actualizaciones

Versionar cambios del contrato y mantener ejemplos, validadores, skills y pruebas en la misma revisión. No sobrescribir proyectos de clientes al actualizar el framework. Probar una actualización con un proyecto ficticio y comparar sus artefactos antes de adoptarla. Para agentes, usar una carpeta o perfil nuevo cuando la instalación existente tenga cambios locales.
