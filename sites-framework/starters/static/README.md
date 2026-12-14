# Starter estático

Landing, catálogo de ofertas, FAQ, consulta contextual y diagnóstico no indexable. Generar con `python3 scripts/framework.py init --config examples/studio/project.json --output projects/studio` desde la raíz del framework.

El renderizador escapa el contenido y valida configuración. Las ofertas no requieren precio; un valor desconocido permanece explícito. Sin WhatsApp configurado se permite copiar el mensaje, sin simular envío.

Servir `site/` con cualquier servidor estático. Nunca servir la raíz del proyecto, que contiene fuentes y documentos de trabajo. No hay backend, captación persistente, envío automático ni analítica externa. Los eventos locales `sites:conversion` distinguen preparación, copia y apertura del canal; no acreditan recepción ni venta.

La página `/analisis/` admite solo información apta para compartir. `noindex` no protege datos privados. La configuración demo bloquea indexación de todo el sitio.
