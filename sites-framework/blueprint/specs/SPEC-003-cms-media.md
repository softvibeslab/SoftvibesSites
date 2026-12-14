# SPEC-003 · CMS y MediaHub

Depende de identidad, roles y registro de artefactos. Base: CMS/medios de Cisne y CAS/editorial de Chez.

## Requisitos

- C01. Contenido por organización, scope global/sucursal y locale; schema de campos y componentes. No permitir editar secretos, código o entidad de cobro desde campos editoriales.
- C02. Guardar crea borrador; enviar crea revisión; publicar exige rol, revisión vigente y medios aprobados. `expected_version` obligatorio para guardar/publicar/restaurar; conflicto responde 409 sin pérdida silenciosa.
- C03. Restaurar crea un nuevo borrador. Publicación es snapshot inmutable y cambio atómico del puntero vigente. Fallo de render conserva publicación anterior.
- C04. Preview autenticada, temporal y restringida al origen autorizado. El sitio público recibe HTML/metadatos del snapshot publicado; el service worker no almacena previews o APIs privadas.
- C05. `Asset` registra checksum, fuente, autor, estado/detalle de derechos, alt, tipo, tamaño, originales, derivados y usos. Dedupe por bytes dentro del tenant; coincidencia de hash entre tenants no concede acceso.
- C06. Validar tamaño, MIME y estructura, normalizar nombres; cuarentena/transcodificación como job. Rechazar HTML/ejecutables; definir política explícita para SVG. Servir derivados aprobados con referencias publicadas, originales por ruta privada.
- C07. Archivar medio con referencias vigentes exige reemplazo o retiro coordinado. El restore de contenido no resucita permisos revocados.
- C08. Contenido editorial y precios operativos usan contratos distintos. Publicar una descripción no modifica stock. Publicar una nueva oferta invalida cotizaciones según política, nunca los snapshots históricos.

## API objetivo

`GET/PUT /v1/content/{scope}/{locale}`; `POST .../submit`, `/publish`, `/restore`; `GET .../preview`; `POST /v1/media`, `GET /v1/media`, `PATCH /v1/media/{id}`, `GET /v1/media/{id}/uses`; trabajos mediante `/v1/jobs/{id}`. Nuevas APIs versionadas; no mezclar sin adaptador `/cms/api` de Cisne con `/api/v1/cms` de Chez.

## Aceptación

Dos editores guardan sobre v1: el primero obtiene v2, el segundo 409. Un editor sin permiso de publicación recibe 403. Un medio privado es inaccesible por URL directa y Range anónimo; pasa a público solo bajo política de publicación. Reiniciar durante transcodificación permite recuperar estado sin perder originales. Restore conserva pedidos y publicación vigente hasta aprobación posterior. Publicar falla si una referencia multimedia es de otro tenant.
