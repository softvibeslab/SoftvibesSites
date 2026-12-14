#!/usr/bin/env node
import { readdir, readFile } from 'node:fs/promises';
import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..');
const allowed = new Set(JSON.parse(await readFile(path.join(root, 'package-files.json'), 'utf8')));
const generated = new Set(['node_modules', 'dist', '.astro', '.git']);
const issues = [];
const seen = new Set();
const patterns = [
  [/\/(?:Users|home)\/[^\s/'"<>]+\//g, 'ruta personal absoluta'],
  [/-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----/g, 'clave privada'],
  [/\bsk-[A-Za-z0-9_-]{24,}\b/g, 'credencial de proveedor'],
  [/\$2[aby]\$\d{2}\$[./A-Za-z0-9]{53}/g, 'hash activo de contraseña'],
];
async function walk(directory) {
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const full = path.join(directory, entry.name), relative = path.relative(root, full).split(path.sep).join('/');
    if (directory === root && generated.has(entry.name)) continue;
    if (entry.isSymbolicLink()) { issues.push(`Enlace simbólico: ${relative}`); continue; }
    if (entry.isDirectory()) { await walk(full); continue; }
    seen.add(relative);
    if (!allowed.has(relative)) { issues.push(`Archivo fuera de allowlist: ${relative}`); continue; }
    if (/^\.env(?:\.|$)/.test(entry.name) || entry.name === 'config.local.php') issues.push(`Configuración privada: ${relative}`);
    const text = await readFile(full, 'utf8');
    for (const [pattern, label] of patterns) { pattern.lastIndex = 0; if (pattern.test(text)) issues.push(`${label}: ${relative}`); }
  }
}
await walk(root);
for (const relative of allowed) if (!seen.has(relative)) issues.push(`Falta archivo distribuible: ${relative}`);
if (issues.length) { console.error(issues.join('\n')); process.exit(1); }
console.log(`${seen.size} archivos permitidos revisados; sin estado local, enlaces simbólicos ni patrones de credenciales.`);
