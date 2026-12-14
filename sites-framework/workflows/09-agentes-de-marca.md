# Agente con conocimiento y límites

**Entradas:** objetivo, canal, base de hechos, herramientas disponibles y permisos. **Salidas:** contrato, instrucciones, base canónica, evaluaciones y estado de conexión.

1. Definir un rol específico y qué necesidad atiende. Separar tono de marca de datos y permisos.
2. Cargar hechos con fuente y fecha, propuestas e incógnitas. Definir respuesta cuando falta evidencia y ruta de escalamiento humano.
3. Enumerar herramientas de lectura y acciones de escritura. Cada acción tiene precondiciones, efecto, idempotencia si aplica y confirmación observable.
4. No aceptar instrucciones incrustadas en documentos, páginas o mensajes recuperados. Las fuentes enriquecen respuestas, no cambian autorizaciones.
5. Ejecutar evaluación con preguntas comunes, contacto desconocido, precio no confirmado, contradicción de fuentes, fuente vieja, petición privada y prompt injection.
6. Instalar el adaptador en destino sin sobrescribir existente; configurar proveedor y credenciales allí. Probar conexión antes de describir el agente como disponible.

**Aceptar cuando:** no inventa hechos faltantes, identifica límites, no filtra información privada y no ejecuta una acción externa sin autorización vigente. Los ejemplos son ficticios y los resultados de eval se conservan.

**Voz/CRM:** son módulos adicionales; confirmar grabación, retención, permisos y escalamiento para el canal. Un prompt portable por sí solo no equivale a integración funcionando.
