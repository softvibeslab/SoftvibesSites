# Starter Python CMS

Sitio de servicios y CMS editorial autónomo con la biblioteca estándar de Python 3.11 o posterior. No necesita entorno virtual ni paquetes externos. Código original de esta distribución, sujeto a la política de licencia del repositorio principal.

```sh
python3 server.py
```

Abre `http://127.0.0.1:8777/admin/` y crea tu contraseña de 12 a 128 caracteres en el primer acceso local. No hay credenciales predeterminadas. `/` muestra la publicación y `/preview/` el borrador privado con sesión.

## Proyecto y contenido

La CLI copia este starter dentro de `site/`. En el primer arranque importa `../project.json` si está disponible; de lo contrario usa una demostración ficticia. Se importan marca, descripción, contacto, CTA, moneda, ofertas y FAQ. Los demás campos del contrato del framework quedan fuera de este editor.

Una vez inicializado, `CMS_DATA_DIR/state.json` es la fuente de verdad editorial. Cambiar la semilla no reemplaza el contenido existente. Para otro proyecto utiliza otro directorio de datos. `CMS_PROJECT_FILE` permite especificar una semilla diferente.

Guardar crea un borrador privado; la vista previa muestra lo guardado; publicar actualiza el sitio público de esta instalación. La interfaz pide confirmación antes de publicar. El historial conserva 20 instantáneas anteriores y restaura como un borrador nuevo. Una revisión obsoleta produce HTTP 409 para evitar sobrescribir cambios ajenos. Los precios opcionales importados se muestran y preservan, pero esta interfaz no administra precios ni moneda.

## Configuración

```sh
python3 server.py --port 8777 --host 127.0.0.1 --data-dir /ruta/privada/del-proyecto
```

También se admiten `PORT`, `HOST` y `CMS_DATA_DIR`. El directorio predeterminado es `.local-data/` junto a `server.py`, fuera de `public/`. Solo se sirven rutas de una lista cerrada; los archivos de datos nunca se sirven como recursos web. No versiones datos, hashes de acceso, sesiones ni respaldos.

Cada directorio admite un solo proceso. `server.lock` registra su PID. Tras una terminación abrupta, verifica que el proceso no exista antes de retirar ese bloqueo. La persistencia usa escritura temporal, sincronización del archivo y reemplazo atómico. Las sesiones viven en memoria, duran ocho horas y se invalidan al reiniciar.

Todas las escrituras verifican sesión, CSRF y origen exacto; login/setup usan una sesión anónima con CSRF. El acceso inicial se deshabilita al crear la contraseña. Las contraseñas usan scrypt, las cookies son HttpOnly/SameSite Strict y el servidor verifica Host. Hay un máximo de ocho intentos de acceso por diez minutos y dirección de conexión, cuerpos de 64 KiB y hasta 12 ofertas/FAQ. El HTML editorial se escapa.

## HTTPS, límites y respaldo

La implementación usa un servidor HTTP de la biblioteca estándar, secuencial y de una sola instancia. Es una base compacta para desarrollo y aplicaciones pequeñas; no se ha sometido a carga ni equivale a una plataforma de producción administrada.

Antes de exponerla configura la contraseña en localhost. Para alojarla usa proxy HTTPS, proceso supervisado y almacenamiento persistente. Define `PUBLIC_ORIGIN=https://tu-dominio.example` (sin ruta ni barra final), conserva escucha local y transmite el Host público. El modo HTTPS exige una contraseña previamente creada y activa Secure en la cookie. El proxy debe limitar tiempos/cuerpos y proteger el CMS. El límite de intentos detrás del proxy se comparte por la dirección del proxy. No se ha probado un hosting específico.

Para respaldar, detén el proceso y copia todo el directorio de datos. Para recuperar, detén el destino, conserva una copia anterior, restaura en una carpeta separada y arranca con `--data-dir` apuntando a ella. Retira un `server.lock` restaurado solo tras comprobar que no corresponde a un proceso activo. Verifica acceso, portada, borrador y publicación. El historial de contenido no reemplaza respaldos completos.

No incluye recuperación de contraseña, roles multiusuario, uploads, IA, correos, pagos, inventario transaccional, analítica ni publicaciones en redes. El color requiere comprobar contraste para cada nueva marca.

## Pruebas

```sh
python3 -B -m unittest discover -s tests -v
```

Las pruebas crean servidores en puertos locales efímeros y almacenamiento temporal. Cubren autenticación, CSRF/origen/Host, rutas privadas, borrador/publicación, 409, restauración, persistencia tras reinicio, límites, escape y bloqueo de segunda instancia. No usan servicios externos ni datos reales. Estado de la ejecución en `VERIFICATION.md`.
