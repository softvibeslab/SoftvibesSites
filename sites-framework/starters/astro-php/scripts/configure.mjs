#!/usr/bin/env node
import { readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
const args = process.argv.slice(2);
if (args.length !== 2 || args[0] !== '--config') throw new Error('Uso: node scripts/configure.mjs --config ../project.json');
const config = JSON.parse(await readFile(path.resolve(args[1]), 'utf8'));
const plain = (value, label, max = 300) => {
  if (typeof value !== 'string' || value.length > max || /[<>\u0000-\u001f]/u.test(value)) throw new Error(`Texto inválido: ${label}`);
  return value.trim();
};
if (config.schema_version !== '1.0' || typeof config.demo !== 'boolean') throw new Error('Se requiere project.json versión 1.0 y demo booleano.');
const name = plain(config.brand?.name, 'brand.name', 100);
if (!name) throw new Error('Falta brand.name');
const domain = new URL(config.domain);
if (!['https:', 'http:'].includes(domain.protocol) || domain.username || domain.password || domain.pathname !== '/' || domain.search || domain.hash) throw new Error('domain debe ser un origen HTTP(S) sin credenciales ni ruta.');
const email = plain(config.contact?.email ?? '', 'contact.email', 254);
if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) throw new Error('Correo inválido.');
const whatsapp = plain(config.contact?.whatsapp ?? '', 'contact.whatsapp', 15);
if (whatsapp && !/^[1-9]\d{7,14}$/.test(whatsapp)) throw new Error('WhatsApp requiere 8–15 dígitos internacionales sin signos.');
const locale = plain(config.locale ?? 'es-MX', 'locale', 35);
const currency = config.currency ?? 'MXN';
if (!['MXN', 'USD', 'EUR'].includes(currency)) throw new Error('Este starter admite MXN, USD o EUR.');
new Intl.NumberFormat(locale, { style: 'currency', currency });
const accent = config.brand?.accent ?? '#136f63';
if (!/^#[\da-f]{6}$/i.test(accent)) throw new Error('brand.accent requiere color hexadecimal de seis dígitos.');
const agenda = plain(config.contact?.calendar_url ?? '', 'contact.calendar_url', 500);
if (agenda) {
  const url = new URL(agenda);
  if (url.protocol !== 'https:' || url.username || url.password) throw new Error('La agenda requiere HTTPS sin credenciales.');
}
const generated = {
  nombre: name, nombreCorto: name, dominio: domain.origin,
  lema: plain(config.brand?.tagline ?? '', 'brand.tagline'),
  descripcion: plain(config.brand?.description ?? '', 'brand.description', 1000),
  idioma: locale, moneda: currency, demo: config.demo, accent,
  telefono: whatsapp ? `+${whatsapp}` : '', telefonoWa: whatsapp,
  waMensaje: `Hola, visité el sitio de ${name} y quiero recibir información.`,
  agenda: agenda || '/contacto', correo: email,
};
const settings = { phone_display: generated.telefono, whatsapp, whatsapp_message: generated.waMensaje, calendar_url: generated.agenda, email };
// Validate every input above before changing any output. Never creates credentials.
await writeFile(path.join(root, 'src/config/site.generated.json'), JSON.stringify(generated, null, 2) + '\n');
await writeFile(path.join(root, 'public/admin/storage/settings.example.json'), JSON.stringify(settings, null, 2) + '\n');
await writeFile(path.join(root, 'public/robots.txt'), `User-agent: *\n${config.demo ? 'Disallow: /' : 'Allow: /\nDisallow: /admin/'}\nSitemap: ${domain.origin}/sitemap-index.xml\n`);
console.log('Identidad, contacto y dominio configurados. Revisa inventario, copy, medios y CMS antes de publicar.');
