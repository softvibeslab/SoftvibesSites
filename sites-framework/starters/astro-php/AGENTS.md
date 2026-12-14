# Starter Astro + PHP

- Mantener marca, inventario y medios ficticios en la distribución.
- Editar sólo `src/`, `public/`, scripts, pruebas y documentación; no modificar `node_modules` ni `dist` manualmente.
- Leer README y `docs/ARCHITECTURE.md` antes de cambiar contratos del CMS.
- Usar `npm run configure -- --config` para el contrato común; no incorporar secretos a la configuración compartida.
- Conservar `demostracion: true` hasta reemplazar datos por información verificada.
- Toda mutación del panel requiere sesión y CSRF; la API usa Bearer independiente. Validar antes de escribir.
- No registrar contraseñas, tokens, formularios recibidos ni credenciales de pruebas.
- Actualizar `package-files.json` al añadir una fuente distribuible; no incluir estado local.
- Ejecutar `npm test` y `npm run lint:php:real` antes de entregar cambios funcionales.
- Publicación, envío real de formularios y cambios en hosting requieren autorización del usuario para el destino.
