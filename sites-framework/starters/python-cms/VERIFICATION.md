# Verificación del starter Python

- Runtime disponible durante la implementación: Python 3.14.7.
- Comando: `python3 -B -m unittest discover -s tests -v`, desde esta carpeta.
- Cinco pruebas de integración incluidas, con bases de estado y puertos temporales.
- Primer intento: el sandbox negó el bind localhost (`PermissionError: Operation not permitted`). Las cinco pruebas se detuvieron en preparación, sin evaluar el CMS.
- La llamada que solicitaba ejecutar las suites fuera del sandbox fue interrumpida; no hay resultado válido de integración. La ejecución final está pendiente del coordinador de la distribución.
- No se ha comprobado producción, TLS, carga ni compatibilidad visual en navegador.

Las pruebas no acceden a cuentas o contenido real. La presencia de scripts no equivale a funcionamiento verificado.
