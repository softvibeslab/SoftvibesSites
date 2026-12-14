# Diagnóstico del workspace y de las bases

## Cobertura y método

Revisión de `AGENTS.md`, catálogo raíz y `PROMPT-TELEGRAM.md`; contraste de las 91 carpetas visibles con el inventario de extracción del 2 de diciembre; lectura de metadatos/portadas de referencia; lectura técnica concentrada en Sites Framework, Cisne Negro y Chez Waffle. Revisión adicional acotada de MenuVibes, Hermes Sites Specialist, productos empaquetados, playbook y dashboard de skills.

Se inventariaron las skills locales mediante metadatos; las 13 del framework se leyeron completas. Se inspeccionaron capacidades de herramientas expuestas en la sesión y binarios disponibles. No se inspeccionaron credenciales, bases operativas, chats privados ni cuentas de proveedores. No se ejecutaron despliegues ni pruebas remotas.

**“Todo el ecosistema” aquí significa mapa de cobertura y dependencias, con profundidad técnica en las dos aplicaciones solicitadas.** No equivale a auditar cada línea de los 91 directorios, todas las skills de terceros ni cada instalación publicada. El CSV distingue clasificación heredada, lectura actual y componentes sin evidencia suficiente. Un directorio tampoco equivale a un producto único.

## Hallazgos del conjunto

| Hallazgo | Evidencia | Implicación para el white label |
|---|---|---|
| Ya existe una base portable | [README del framework](../framework/README.md), CLI y tests | Extender esa base; evitar un segundo framework paralelo |
| El catálogo no es una fuente completa de estado | 50 entradas en `index.html`; 91 carpetas visibles; snapshot previo de 79 | Catálogo generado desde registro con alcance, fecha y variante canónica |
| Hay varios niveles de madurez | Starters ejecutables, recipes, propuestas, CMS demo y aplicaciones operativas | Estado por capacidad y entorno, no una etiqueta global “terminado” |
| Existen documentos heredados de otra plantilla | Títulos de README aún mencionan Vive Mar o GARVI en otros proyectos | Validar identidad contra fuente y salida; no usar README como única evidencia |
| Reglas de selección divergen | Specialist exige Envato para create/adapt; workspace prioriza base del mismo nicho | Política canónica: inventario primero; Envato si nicho nuevo; autorización vigente por acción |
| Hay activos comerciales repetibles | Diagnóstico, propuesta, antes/después, manual, QR, plan, capacitación | El producto incluye entregables y su proceso, además de la aplicación |
| El control de versiones está incompleto | Cambios y carpetas sin seguimiento en workspace; framework con archivos untracked | Establecer baseline versionada antes de extraer o actualizar clientes |
| La validación documental tiene un hueco | `check_docs.py`: enlace a `docs/VALIDATION.md` no distribuido | Incluir documentación y links como condición de release |

Las referencias a producción en README son antecedentes declarados. La sesión no vuelve a certificar esos destinos. Se observó documentación antigua del agente de Cisne que aún menciona una incidencia DNS resuelta en el README posterior: la fecha y el componente importan.

## Cisne Negro: qué convertir en producto

Fuente canónica de aplicación: [hosting-independiente](referencias-origen.md). El `sitio/` y `backend/` superiores conservan otra generación; no fusionarlos por nombre o antigüedad.

| Capacidad | Evidencia de implementación | Decisión |
|---|---|---|
| CMS y revisiones | `backend/cms_server.py`: borrador, publicación, restore, permisos y preview | Extraer lifecycle editorial, separar renderer específico de marca |
| MediaHub | `backend/cms_media.py`, pruebas de imagen/video privado hasta publicación | Reutilizar patrón de originales/derivados/usos y pipeline FFmpeg |
| Operación de mesa | `backend/club_server.py`: pedidos, cuentas, transferencias, cobros y cortes | Módulo `dine-in`, independiente de pickup/delivery |
| Pasaporte | Check-in, visitas, recompensa y canje | Motor de lealtad por visitas, con reglas configurables |
| Agente editorial | `agent_content.py`, `agent_runtime.py`, bridge y worker Hermes | Adaptador opcional y evaluado; no dependencia obligatoria del CMS |
| Contenido y consultoría | Estrategia, propuestas, ROI, renovación y manual | Plantillas neutrales con cifras y fuentes del nuevo negocio |
| Portabilidad operativa | Docker, launcher, paquete y respaldo | Convertir rutas, dominios, servicios y prefijos en configuración |

Los tests de operación y CMS seleccionados pasaron: **20 pruebas**. No se revalidó el proveedor de IA ni la conexión de Telegram. El Content Hub del árbol histórico aparece parcialmente construido y no debe anunciarse como módulo editorial plenamente integrado en la instalación canónica.

Acoplamientos observados: nombres `CISNE_*`, cookies/rutas de marca, vocabulario de cerveza, perfiles y reglas de Pasaporte, templates HTML específicos y servicios propios. `club_server.py` tiene 1,963 líneas en la copia inspeccionada. Una sustitución de nombres no separaría dominios, permisos y estados.

## Chez Waffle: qué convertir en producto

Fuente canónica: [app/](referencias-origen.md). Se observaron `db.py`, `service.py`, `server.py`, `payments.py`, frontend de mesa y contratos/tests.

| Capacidad | Comportamiento observado | Decisión |
|---|---|---|
| Catálogo/sucursales | Productos comunes, ofertas por sede, horarios/CP/cupo y verificación | Base de `catalog` y `branches` |
| Cotización/pedido | Cálculo servidor, caducidad, snapshots, idempotencia y reserva atómica | Base de `commerce` conservando invariantes y pruebas |
| Pago/reembolso | Stripe alojado, firma, deduplicación, revisión de pagos tardíos | Adaptador separado; pruebas sandbox antes de activar un comercio |
| Roles operativos | Owner, manager, editor, kitchen, driver y customer con alcance de sede | RBAC + scope, a extender con agencia/organización |
| Club | Ledger, ganancia tras pago y entrega, canje/reversos | Motor por gasto/pedido, distinto del Pasaporte por visitas |
| Encuestas | Una respuesta por pedido, NPS/CSAT y denominadores | Módulo de feedback con alcance explícito |
| CMS | Borrador/revisión/publicación, CAS y restore a borrador | Contrato editorial compartido con renderer reemplazable |
| Entrega | 33 familias, guía visual, presentaciones, propuesta y manual por rol | Plantilla del portal de entrega y registro de artefactos |

**30 pruebas del backend aprobadas** en esta revisión. Cubren concurrencia de última unidad, permisos, versiones, ledger, reembolsos, firma, privacidad y HTTP. No se procesó ningún pago externo.

Acoplamientos observados: archivo `chez-waffle.sqlite3`, prefijos `CHEZ_*`, nombre en Checkout, moneda `mxn`, sucursal predeterminada y requisitos concretos del seed. `service.py` tiene 1,818 líneas y reúne varios dominios. El esquema contiene `branch_id`, pero no `tenant_id`: multisucursal no acredita aislamiento entre organizaciones.

## Diferencias que no deben borrarse al generalizar

1. **Mesa:** Cisne registra pedidos/cuentas/cobros; Chez prepara un resumen para mostrar/copiar/compartir al mesero. El módulo `dining.js` declara que no envía ni crea pedidos. El preset debe elegir `table-summary` o `dine-in` y comunicar la diferencia.
2. **Lealtad:** visitas y recompensas frente a puntos por importe y pedido completado. Compartir interfaz de reglas y ledger cuando corresponda; no traducir históricos sin una política de migración validada.
3. **Publicación:** un precio en borrador no debe cambiar órdenes. El contrato comercial aprobado necesita versión propia, aunque se edite en el mismo panel.
4. **Sucursales:** las nueve ubicaciones documentadas de Chez no son nueve restaurantes activos. Estado documental, estado operativo y habilitación de venta deben conservarse por separado.
5. **Demostraciones:** Chez tiene un escenario de presentación de 384 pedidos en navegador y otro de 180 pedidos iniciales en SQLite. No sumarlos ni convertirlos en resultados del negocio.
6. **Pagos:** la configuración observada de Chez admite una entidad receptora por instancia. Una red de franquicias con diferentes receptores requiere otro diseño, onboarding y conciliación.

## Qué reutilizar, adaptar, construir y excluir

| Acción | Alcance |
|---|---|
| Reutilizar | CLI/validators/exportadores/packager del framework, lifecycle editorial, invariantes transaccionales, QA, estructura de documentación y evidencia |
| Adaptar | Branding, catálogo, sucursales, módulos de mesa, loyalty, CMS, medios, propuestas, manuales y agentes |
| Construir | Registro de 33 familias, generadores coordinados, runtime neutral, contrato de módulos, actualización con migraciones, Agency y control plane Cloud |
| Evaluar antes de integrar | Tenant/RLS de MenuVibes, handoff del Specialist, piezas de productos existentes, conectores SaaS |
| Excluir de la distribución | Identidad de clientes, originales multimedia, datos operativos, contratos comerciales, credenciales, sesiones, historial Git ajeno y licencias no concedidas |

No proponer una migración automática de Cisne o Chez como primer paso. La prueba de reutilización debe realizarse con marcas ficticias y datos sintéticos. Después se podrá evaluar cada migración, con exportación consistente, mapeo de datos, ensayo y reversión.
