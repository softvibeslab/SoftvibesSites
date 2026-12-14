# Adaptador Claude

El instalador crea una super-skill `sites-framework` con un launcher `SKILL.md`, las 13 skills hijas y el contexto completo de la distribución. Las referencias relativas permanecen válidas porque el bundle conserva su estructura. No instala 13 copias que dependan de una ruta externa.

```sh
python3 scripts/install_agent.py --agent claude --dest /ruta/fisica/skills
python3 scripts/install_agent.py --agent claude --dest /ruta/fisica/skills --install
```

Destino final: `/ruta/fisica/skills/sites-framework`. Elegir una carpeta de skills reconocida por la instalación concreta del agente. El primer comando muestra el plan sin crear directorios; el segundo exige que el destino final no exista. No sobrescribe instalaciones anteriores.

Invocar `$sites-framework` o indicar al agente que lea `sites-framework/SKILL.md`. El launcher dirige a `skills/operar-framework/SKILL.md`; los procedimientos seleccionan las skills hijas necesarias.

No se configuran modelos, permisos globales, cuentas ni conectores. La detección automática depende del entorno del agente; la validación del paquete comprueba archivos y referencias, no una sesión real del producto.

Consultar [guía completa](../../docs/AGENT-INSTALL.md).
