#!/usr/bin/env node
import { readdir } from 'node:fs/promises';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
const root = path.resolve(import.meta.dirname, '..');
const files = [path.join(root, 'scripts/dev-router.php')];
async function collect(dir) {
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) await collect(full);
    else if (entry.name.endsWith('.php')) files.push(full);
  }
}
await collect(path.join(root, 'public'));
for (const file of files) {
  const result = spawnSync('php', ['-l', file], { encoding: 'utf8' });
  if (result.error || result.status !== 0) { console.error(result.error?.message || result.stdout + result.stderr); process.exit(1); }
}
console.log(`${files.length} archivos válidos según el intérprete PHP.`);
