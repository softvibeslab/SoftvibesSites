# Verificación del starter Node

- Runtime disponible durante la implementación: Node.js 24.15.0.
- Comando de integración: `npm test`, desde esta carpeta.
- Cinco pruebas de integración incluidas; cada una agrupa un recorrido completo.
- Primer intento: el sandbox rechazó los puertos locales con `listen EPERM`. Resultado 1/5, cuatro pruebas no pudieron iniciar sus servidores. Esto no demuestra funcionamiento del CMS.
- La solicitud de ejecución fuera del sandbox fue interrumpida antes de recibir un resultado. La ejecución completa sigue pendiente del coordinador de la distribución.
- No se ha comprobado producción, hosting, TLS, carga ni compatibilidad visual en navegador.

Los cambios posteriores a ese intento deben incluirse al ejecutar la suite final. No interpretar la presencia de pruebas como una ejecución aprobada.
