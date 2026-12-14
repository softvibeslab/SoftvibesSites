# Manual de revisión, operación y mantenimiento

## Iniciar

Requiere Python 3.11 o posterior. Desde la carpeta del proyecto:

```sh
python3 app/backend/server.py --host 127.0.0.1 --port 8108 --data-dir app/.local --demo
```

Abrir http://127.0.0.1:8108/. También puede ejecutarse `START.command`. El servidor solo escucha en esta computadora. No abrir app/public/index.html directamente: el menú y las funciones necesitan la API. No usar `http.server` sobre la raíz.

El primer inicio crea seis cuentas aleatorias en `app/.local/ACCESOS-LOCALES.txt`. Ese archivo es privado; no incluirlo en capturas, entregas públicas ni ZIP. Si 8108 está ocupado, usar otro puerto; los QR locales deben regenerarse para coincidir. Variables QH_ y Stripe se leen del entorno, no de archivos .env automáticamente.

## Recorrido restaurante

1. Seleccionar Playa o Tulum, buscar producto y elegir modificadores.
2. Revisar selección. Elegir horario y calcular total; el servidor valida precios y cupos.
3. Usar nombre/teléfono ficticios y aceptar el aviso del piloto. Crear pedido demo.
4. Si se eligió pago online simulado, confirmarlo desde la sesión que creó el pedido. No se abre una pasarela real.
5. Como owner/manager, registrar efectivo si corresponde y pasar accepted → preparing → ready → collected.
6. Revisar dashboard, Club si había una cuenta cliente, y encuesta del pedido completado.

Los pedidos de la revisión quedan en la BD local y se identifican como demo. No son ventas. La distribución no los incluye. El gerente/cocina demo tienen alcance Playa por defecto; owner puede revisar ambas sedes. El rol driver existe para la API, pero reparto propio no se activa en esta semilla.

## Recorrido de licencias

Abrir /licencias/, introducir datos ficticios y marcar consentimiento. Se obtiene folio local; no hay envío a la marca. Owner abre Administración → Licencias y registra revisión, calificación, reunión o cierre. El cambio de estado no agenda ni contacta a nadie. Una solicitud no concede territorio ni crea un contrato. Marketing permanece separado.

## Editor y contenido

Owner puede editar global; manager/editor trabajan su sede. Elegir idioma antes de modificar. Guardar crea borrador; vista previa muestra borrador; enviar a revisión y publicar en piloto aplica la nueva versión. Editor no publica. Restaurar genera otro borrador. Un conflicto de versión requiere recargar y comparar; no insistir con una versión antigua.

Biblioteca: revisar fuente, autor, alt y derechos antes de aprobar medios para publicación. El piloto incorpora solo logo y fachada de fuente pública. Los PDF permanecen en el archivo documental. El calendario de contenidos y los briefs son planificación, no publicaciones programadas.

## Roles

| Rol | Alcance | Acciones principales |
|---|---|---|
| Owner | Instancia | Equipo, licencias, catálogo, CMS, operación y métricas |
| Manager | Sedes asignadas | Operación, precios, cobros/reembolsos demo, publicación de sede |
| Editor | Sedes asignadas | Borradores, revisión, biblioteca y briefs |
| Kitchen | Sedes asignadas | Preparar y marcar listo, sin contacto innecesario |
| Driver | Pedidos asignados | Estados de reparto por API; sin reparto configurado inicialmente |
| Customer | Cuenta propia | Club, historial y consentimiento |

Las pantallas son una selección de la API. Alta de usuarios, uploads, asignación de repartidor y canje avanzado están en backend; no se presentan como botones completos del piloto.

## Respaldo y recuperación

`python3 scripts/backup.py --data-dir app/.local --output /ruta/privada/respaldo-nuevo` utiliza backup de SQLite y copia uploads. La carpeta de salida debe ser nueva. Incluye datos privados; mantener fuera de la distribución. Para restaurar: detener servidor, copiar respaldo a una carpeta privada nueva, verificar `PRAGMA integrity_check`, y arrancar con `--data-dir` apuntando allí. No copiar solo el archivo SQLite durante escrituras/WAL.

Las imágenes originales del Media Hub y la configuración se conservan con el proyecto, no dentro de la BD. Cambiar de computadora puede requerir reimportar el manifest para actualizar rutas absolutas internas de medios. El paquete limpio crea su propia BD y rutas.

Para reiniciar un escenario, conservar primero respaldo y usar un nuevo directorio de datos. El piloto no contiene una acción de borrado masivo. Retención comercial y solicitudes de eliminación requieren un procedimiento aprobado antes de recibir datos reales; no hay retención programada activa.

## Mantenimiento propuesto

Semanal: revisar enlaces críticos, pedidos pendientes de prueba/operación y publicaciones de la semana. Mensual: confirmar menú, horario, contacto, activos y pruebas de restauración. Tras cambios de precios: generar nueva versión y verificar cotización. Tras actualización técnica: ejecutar suite y verificar ZIP limpio. Registrar decisiones y evidencias, sin secretos.
