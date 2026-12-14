# Qué Huevos — piloto white label

Entrega del 14 de diciembre de 2026 · America/Cancun. Dos objetivos confirmados: clientes del restaurante y expansión mediante licencias de uso de marca. Demostración publicada en **https://quehuevos.softvibes.art/**; [estado del dominio y despliegue](docs/10-despliegue.md). Pedidos, cobros y solicitudes siguen siendo simulados.

## Abrir el piloto

Sitio: https://quehuevos.softvibes.art/ · Informe: https://quehuevos.softvibes.art/informe/ · Equipo y entregables: https://quehuevos.softvibes.art/entrega/ (requiere sesión).

### Ejecutar en local

Requiere Python 3.10 o superior. El runtime usa únicamente la biblioteca estándar; no instala dependencias ni llama servicios de pago en modo demo.

```sh
cd que-huevos
sh scripts/start.sh
```

En macOS también puedes abrir `START.command`. Si el ZIP perdió permisos de ejecución, usa el comando anterior.

- Sitio y menú: http://127.0.0.1:8108/
- Licencias: http://127.0.0.1:8108/licencias/
- Equipo: http://127.0.0.1:8108/admin/
- Centro privado de entrega: http://127.0.0.1:8108/entrega/
- Informe ejecutivo: http://127.0.0.1:8108/informe/

El primer arranque crea cuentas locales y contraseñas nuevas en `app/.local/ACCESOS-LOCALES.txt`. Usa **owner** para revisar todos los módulos. No compartas este archivo. El ZIP excluye credenciales, bases y pruebas de la sesión. Una copia limpia empieza sin pedidos ni solicitudes.

Otro puerto: `QH_PORT=8110 sh scripts/start.sh`. Los cuatro QR se regeneraron para el dominio de publicación; verificar DNS y destinos antes de imprimir. Para una prueba local: `python3 scripts/generate_qr.py --base-url http://127.0.0.1:8108`.

## Revisar la entrega

1. [Diagnóstico y evidencia](docs/01-diagnostico.md): 20 fuentes, cobertura parcial de redes y contradicciones.
2. [Diseño](docs/02-diseno.md): identidad propuesta y recorridos de restaurante y licencias.
3. [Plan de seis semanas](docs/03-plan.md): hitos, responsables, dependencias y aceptación.
4. [Diez SPECS](docs/specs/README.md): contratos y pruebas por capacidad.
5. [Matriz de 33 familias](entregables/matriz-entrega.csv): estado de cada artefacto.
6. [Manual](docs/06-manual.md) y [QA](docs/qa.md): operación, verificaciones y límites.

El centro de entrega reúne informes HTML, tres presentaciones PDF, calendario XLSX/CSV de 16 piezas, simulador de hipótesis y constructor de briefs por reglas. El corpus de marca y el contrato del asistente están documentados; no hay un agente externo desplegado.

## Actualización visual y de contenido

Logo original y estilo tropical, 21 fotos de catálogo de Playa (17 vinculadas a productos), filtro visual, búsqueda sin acentos, reseñas atribuidas de Google y Tripadvisor y acceso a Rappi/WhatsApp. Cinco imágenes referenciales se excluyen del sitio. [Criterios, fuentes y límites](docs/11-rediseno-marca.md). Regenerar datos públicos con `python3 scripts/build_brand.py`.

## Qué funciona en local

Sitio ES/EN, menú curado de 102 productos con precios separados para Playa del Carmen y Tulum, variantes, carrito, cotización, recogida y seguimiento demo. CMS versionado, biblioteca de medios, permisos de equipo, propuestas de Club y encuesta. Captación de licencias con consentimiento, bandeja privada y seguimiento. Administración y parte de las variantes permanecen en español.

El motor técnico se adaptó de Chez Waffle, seleccionado por el inventario de desayuno/brunch. Se registró la [procedencia técnica](docs/procedencia-codigo.json); no se transfirieron datos, cuentas ni activos del cliente fuente. Es una instancia por marca, no una plataforma SaaS multiempresa.

## Verificar y empaquetar

```sh
python3 -m unittest discover -s app/tests -v
node app/tests/test_brand.mjs
python3 scripts/check_project.py
python3 scripts/package.py
```

El empaquetador produce `release/que-huevos-piloto-2026-12-14.zip`, su SHA-256 y `verification.json`. Comprueba CRC, hashes, referencias y arranque desde una extracción temporal limpia. Regenera informes con `python3 scripts/build_delivery.py`. El calendario está en `factory/content.csv`; su exportación usa opcionalmente el framework descrito en `factory/README.md`. Los QR requieren opcionalmente `qrcode` para regenerarse; ya se incluyen los SVG.

Respaldo privado, fuera del directorio de datos:

```sh
python3 scripts/backup.py --data-dir app/.local --output /tmp/que-huevos-respaldo-nuevo
```

## Antes de una operación real

Confirmar menú completo, precios, empaque, teléfonos, horarios, operador, derechos de activos y condiciones de licencias. Validar privacidad, pagos, hosting, restauración, accesibilidad y recorridos con el equipo. Las fuentes públicas no sustituyen aprobación operativa. Delivery propio, pagos reales, mensajería y POS no están activados. La autorización de publicar la demo no activa esos servicios. El plan detalla estos pendientes.

Nunca servir la raíz como directorio estático: contiene investigación y documentación privada. Utilizar el servidor incluido, que protege `/entrega/`, `/analisis/` y `/media-hub/` por rol.


## Huella digital y galería del establecimiento

Investigación ampliada: docs/12-huella-digital.md. Implementación y aceptación: docs/13-implementacion-huella-digital.md. Expediente: research/digital-footprint/, 22 fichas y protocolo de actualización. Reporte público: /informe/huella-digital/; galería: /experiencia/.

Ocho fotografías nuevas, nueve vistas en galería, 36 activos en Media Hub. Fuentes y archivos históricos identificados; derechos comerciales pendientes. Reproducir la selección con `python3 scripts/build_places.py`. Verificar con `node --no-warnings app/tests/test_places.mjs` además de la suite existente.
