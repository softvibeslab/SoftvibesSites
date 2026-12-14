# Starter Node editorial

Sitio de servicios y CMS editorial autónomo. Requiere Node.js 22 o posterior; no necesita `npm install`. Código original de esta distribución, con la política de licencia del repositorio principal.

```sh
node server.mjs
```

Abre `http://127.0.0.1:4188/admin/`. En el primer acceso local crea una contraseña propia de 12 a 128 caracteres. No existe cuenta ni contraseña predeterminada. La portada está en `/`; la vista previa privada en `/preview/`.

## Usar el proyecto generado

La CLI del framework copia este starter a `site/`. Arranca desde esa carpeta. En el primer inicio el CMS importa `../project.json` si existe; en otro caso crea una demostración ficticia. Importa marca, descripción, contacto, CTA, moneda, ofertas y FAQ. Los demás campos del proyecto no son editables en este starter.

Después del primer inicio, `CMS_DATA_DIR/state.json` es la fuente editorial. Cambiar `project.json` no sobreescribe el CMS. Para iniciar otro proyecto, elige un directorio de datos nuevo; no borres los datos existentes. `CMS_PROJECT_FILE` permite escoger otro JSON inicial.

## Recorrido editorial

1. Edita nombre, título, descripción, color, contacto, ofertas y preguntas.
2. **Guardar borrador** conserva una revisión privada.
3. **Vista previa guardada** muestra ese borrador con sesión iniciada.
4. **Publicar borrador guardado** actualiza el contenido visible de esta instalación.
5. **Historial** conserva hasta 20 instantáneas anteriores. Restaurar crea un borrador nuevo, sin modificar la publicación.

El CMS rechaza con HTTP 409 una escritura sobre una revisión obsoleta. Recargar descarta cambios locales: conserva aparte el texto que quieras recuperar. Los precios opcionales importados se muestran y se conservan al editar; este editor no ofrece gestión de precios, moneda, pagos, inventario ni pedidos.

## Configuración y almacenamiento

| Variable | Valor por defecto | Uso |
|---|---|---|
| `HOST` | `127.0.0.1` | Interfaz de escucha |
| `PORT` | `4188` | Puerto HTTP |
| `CMS_DATA_DIR` | `.local-data/` junto a `server.mjs` | Datos privados y bloqueo de proceso |
| `CMS_PROJECT_FILE` | `../project.json` | Semilla, solo al crear almacenamiento |
| `PUBLIC_ORIGIN` | Vacío, modo local | Origen HTTPS exacto, sin ruta ni barra final |

Solo se sirven rutas expresamente permitidas. `public/` contiene los recursos de interfaz; el estado y su hash de contraseña permanecen fuera de esa carpeta. No subas `.local-data/`, secretos ni respaldos a Git o al ZIP. Un único proceso puede usar cada directorio de datos. El archivo `server.lock` contiene su PID; tras una terminación abrupta comprueba que ese proceso ya no exista antes de retirar el bloqueo.

Las sesiones duran hasta ocho horas y se invalidan al reiniciar. Todas las escrituras requieren sesión de navegador, origen exacto y CSRF; el login/setup usan una sesión anónima inicial. El alta inicial se cierra al crear la contraseña. Existe un límite de ocho intentos por diez minutos y dirección de conexión. Los cuerpos JSON admiten hasta 64 KiB; el contenido admite hasta 12 ofertas y 12 preguntas. No se ejecuta HTML introducido por el editor.

## Alojamiento y recuperación

Este starter no se despliega como archivos estáticos. Antes de exponerlo, configura el acceso en localhost. Para producción coloca un proxy HTTPS delante, conserva `HOST=127.0.0.1`, define `PUBLIC_ORIGIN=https://tu-dominio.example` y transmite el encabezado Host público sin cambios. El modo HTTPS requiere una contraseña ya creada y activa cookies Secure. El proxy debe limitar cuerpos/tiempos y acceso al CMS; el proceso necesita almacenamiento persistente y supervisión. El límite de login detrás del proxy se comparte por su dirección. No se ha validado un proveedor concreto.

Detén el proceso antes de respaldar `CMS_DATA_DIR/` completo. Para restaurar, detén el destino, conserva su copia anterior, recupera el respaldo en un directorio independiente, retira únicamente un `server.lock` cuyo proceso no exista y arranca con ese directorio. Comprueba login, portada, borrador y publicación. El historial editorial no sustituye estos respaldos. No hay recuperación de contraseña ni múltiples administradores en esta versión.

## Verificación

```sh
npm test
node --check server.mjs
node --check public/app.js
```

Las pruebas levantan servidores en puertos locales efímeros con carpetas temporales. Cubren acceso, CSRF/origen/Host, rutas privadas, aislamiento borrador/publicación, conflictos, restauración, reinicio, validación, escape HTML, tamaños y límites de login. No llaman servicios externos. Ver `VERIFICATION.md` para el estado de ejecución.

No incluye uploads, biblioteca multimedia, IA, correos automáticos, analítica ni publicación en redes. Publicar desde el CMS cambia únicamente esta instalación.
