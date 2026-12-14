# Extracción y release white label

**Entradas:** componentes aprobados, registro de extracción, versión y alcance de distribución. **Salidas:** árbol limpio, ZIP, manifiesto, checksum e informe de portabilidad.

1. Seleccionar patrones y archivos por utilidad, mantenimiento y evidencia. Registrar transformación y derechos; mantener herramientas externas como referencias o dependencias explícitas.
2. Reescribir identidad, configuración y ejemplos. Excluir secretos, clientes, multimedia privada, exportaciones reales, bases, sesiones, recibos, histórico Git, dependencias y builds.
3. Separar código operativo de recetas. Asegurar que registro, README y CLI coincidan con capacidades reales.
4. Ejecutar `audit PATH` y revisar hallazgos. Preparar con `pack --output DIR` y validar con `verify ZIP` usando la CLI del framework.
5. Extraer en un directorio nuevo y generar un proyecto ficticio. Ejecutar doctor, validate, render y exportación de matriz; revisar referencias de skills instaladas y ausencia de rutas de origen.
6. Verificar reproducibilidad del paquete bajo el contrato de la CLI. Registrar versión, SHA-256 y resultados; explicar integraciones no conectadas.

**Aceptar cuando:** clon limpio y ZIP permiten iniciar sin datos de la máquina original; manifiesto coincide; ejemplos no contienen clientes reales; no hay capacidad anunciada solo por nombre de carpeta.

**Salida a repositorio:** iniciar un historial nuevo y conservar licencia/avisos correspondientes. Push, publicación de release y contacto externo requieren autorización explícita; el empaquetado local no los activa.
