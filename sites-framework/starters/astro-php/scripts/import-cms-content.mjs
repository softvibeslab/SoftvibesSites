#!/usr/bin/env node
import { readFile, writeFile, lstat } from 'node:fs/promises';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '..');
if (process.argv.length !== 3) throw new Error('Uso: npm run import:cms -- /ruta/contenido.json');
const source = JSON.parse(await readFile(path.resolve(process.argv[2]), 'utf8'));
const content = source.version === 1 ? source.content : source;
if (!content || typeof content !== 'object' || Array.isArray(content)) throw new Error('Contenido inválido.');
const text = (value, label, limit = 100000) => {
  if (typeof value !== 'string' || value.length > limit || /[<>\u0000]/.test(value)) throw new Error(`${label}: texto inválido; no se admite HTML crudo.`);
  return value.trim();
};
const number = (value, label, minimum) => {
  if (typeof value !== 'number' || !Number.isFinite(value) || value < minimum) throw new Error(`${label}: número inválido.`);
  return value;
};
const flag = (value, fallback) => {
  if (value !== undefined && typeof value !== 'boolean') throw new Error('Bandera inválida.');
  return value ?? fallback;
};
const image = value => {
  value = text(value ?? '', 'imagen', 300);
  if (value && !/^\/img\/[a-zA-Z0-9/_-]+\.(svg|jpg|jpeg|png|webp|gif)$/.test(value)) throw new Error('La imagen debe ser una ruta local /img/.');
  return value;
};
const list = value => {
  if (!Array.isArray(value ?? []) || (value ?? []).length > 100) throw new Error('Lista inválida.');
  return (value ?? []).map(item => text(item, 'lista', 1000));
};
const entries = [];
for (const collection of ['properties', 'blog']) {
  const items = content[collection] ?? {};
  if (!items || typeof items !== 'object' || Array.isArray(items) || Object.keys(items).length > 1000) throw new Error('Colección inválida.');
  for (const [slug, item] of Object.entries(items)) {
    if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(slug) || !item || typeof item !== 'object' || Array.isArray(item)) throw new Error('Identificador inválido.');
    const title = text(item.title, 'título', 300);
    if (!title) throw new Error('El título es obligatorio.');
    const body = text(item.body ?? '', 'Markdown');
    if (/(javascript|vbscript|data)\s*:/i.test(body)) throw new Error('Markdown con protocolo no permitido.');
    let fields;
    if (collection === 'properties') {
      if (!['MXN', 'USD', 'EUR'].includes(item.currency) || !['venta', 'preventa', 'entrega-inmediata', 'reservada'].includes(item.status)) throw new Error('Moneda o estatus inválido.');
      fields = {
        titulo: title, resumen: text(item.summary ?? '', 'resumen'), precio: number(item.price, 'precio', 0),
        moneda: item.currency, tipo: text(item.type ?? '', 'tipo'), zona: text(item.zone ?? '', 'zona'),
        ubicacion: text(item.location ?? '', 'ubicación'), m2: number(item.area, 'superficie', Number.MIN_VALUE),
        imagen: image(item.image), destacada: flag(item.featured, false), demostracion: flag(item.demo, true),
        estatus: item.status, caracteristicas: list(item.features), formasPago: list(item.payment),
      };
      for (const [input, output] of [['bedrooms', 'recamaras'], ['bathrooms', 'banos']]) {
        if (item[input] != null) {
          if (!Number.isInteger(item[input])) throw new Error('Habitaciones/baños deben ser enteros.');
          fields[output] = number(item[input], input, 0);
        }
      }
    } else {
      const date = text(item.date, 'fecha', 10);
      if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || Number.isNaN(Date.parse(date)) || new Date(date).toISOString().slice(0, 10) !== date) throw new Error('Fecha inválida.');
      fields = { titulo: title, descripcion: text(item.description ?? '', 'descripción'), fecha: date, imagen: image(item.image), borrador: flag(item.draft, true) };
    }
    const destination = path.join(root, 'src/content', collection === 'properties' ? 'propiedades' : 'blog', `${slug}.md`);
    const existing = await lstat(destination).catch(error => { if (error.code === 'ENOENT') return null; throw error; });
    if (existing && (!existing.isFile() || existing.isSymbolicLink())) throw new Error('El destino debe ser un archivo regular.');
    entries.push([destination, `---\n${Object.entries(fields).map(([key, value]) => `${key}: ${JSON.stringify(value)}`).join('\n')}\n---\n\n${body}\n`]);
  }
}
// All records are validated before the first write. Missing records are never deleted.
for (const [destination, markdown] of entries) await writeFile(destination, markdown);
console.log(`${entries.length} archivos sincronizados; ejecuta npm test antes de publicar.`);
