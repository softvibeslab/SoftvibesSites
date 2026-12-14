import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, readFile, writeFile, cp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const root = path.resolve(import.meta.dirname, '..');
async function fixture(t) {
  const dir = await mkdtemp(path.join(tmpdir(), 'astro-starter-test-'));
  t.after(() => rm(dir, { recursive: true, force: true }));
  for (const name of ['scripts', 'src/config', 'src/content/propiedades', 'src/content/blog', 'public/admin/storage']) await mkdir(path.join(dir, name), { recursive: true });
  for (const file of ['scripts/configure.mjs', 'scripts/import-cms-content.mjs', 'src/config/site.generated.json', 'public/admin/storage/content.example.json']) await cp(path.join(root, file), path.join(dir, file));
  return dir;
}
function run(dir, script, ...args) {
  return spawnSync(process.execPath, [path.join(dir, 'scripts', script), ...args], { encoding: 'utf8', cwd: dir });
}
const project = { schema_version: '1.0', demo: true, brand: { name: 'Agencia Demo', tagline: 'Con claridad', description: 'Sitio de prueba', accent: '#136f63' }, domain: 'https://example.org', locale: 'es-MX', currency: 'MXN', contact: { email: 'hola@example.org', whatsapp: '' } };

test('configuración común cambia marca, dominio y modo demo sin generar credenciales', async t => {
  const dir = await fixture(t);
  await writeFile(path.join(dir, 'project.json'), JSON.stringify(project));
  const result = run(dir, 'configure.mjs', '--config', 'project.json');
  assert.equal(result.status, 0, result.stderr);
  const config = JSON.parse(await readFile(path.join(dir, 'src/config/site.generated.json')));
  assert.equal(config.nombre, project.brand.name);
  assert.equal(config.dominio, project.domain);
  assert.match(await readFile(path.join(dir, 'public/robots.txt'), 'utf8'), /Disallow: \//);
  await assert.rejects(readFile(path.join(dir, 'public/admin/config.local.php')), { code: 'ENOENT' });
});

test('configuración rechaza URLs ejecutables y marcado antes de modificar archivos', async t => {
  const dir = await fixture(t), before = await readFile(path.join(dir, 'src/config/site.generated.json'), 'utf8');
  for (const invalid of [{ ...project, domain: 'javascript:alert(1)' }, { ...project, brand: { ...project.brand, name: '<script>bad</script>' } }, { ...project, contact: { calendar_url: 'javascript:alert(1)' } }]) {
    await writeFile(path.join(dir, 'project.json'), JSON.stringify(invalid));
    assert.notEqual(run(dir, 'configure.mjs', '--config', 'project.json').status, 0);
    assert.equal(await readFile(path.join(dir, 'src/config/site.generated.json'), 'utf8'), before);
  }
});

test('importador acepta export del CMS y respaldo, preserva archivos ausentes', async t => {
  const dir = await fixture(t), content = JSON.parse(await readFile(path.join(dir, 'public/admin/storage/content.example.json')));
  await writeFile(path.join(dir, 'src/content/blog/manual.md'), 'Conservar');
  for (const payload of [content, { version: 1, content }]) {
    await writeFile(path.join(dir, 'content.json'), JSON.stringify(payload));
    const result = run(dir, 'import-cms-content.mjs', 'content.json');
    assert.equal(result.status, 0, result.stderr);
    assert.match(await readFile(path.join(dir, 'src/content/propiedades/residencia-demostracion.md'), 'utf8'), /demostracion: true/);
    assert.equal(await readFile(path.join(dir, 'src/content/blog/manual.md'), 'utf8'), 'Conservar');
  }
});

test('importador no hace escrituras parciales ante traversal, HTML o números inválidos', async t => {
  const dir = await fixture(t), content = JSON.parse(await readFile(path.join(dir, 'public/admin/storage/content.example.json')));
  const original = content.properties['residencia-demostracion'];
  for (const [slug, extra] of [['../escape', {}], ['incorrecta', { price: 'NaN' }], ['incorrecta', { body: '<script>alert(1)</script>' }], ['incorrecta', { image: '/img/../admin/config.local.php' }]]) {
    const payload = { ...content, properties: { ...content.properties, [slug]: { ...original, ...extra } } };
    await writeFile(path.join(dir, 'content.json'), JSON.stringify(payload));
    assert.notEqual(run(dir, 'import-cms-content.mjs', 'content.json').status, 0);
    await assert.rejects(readFile(path.join(dir, 'src/content/propiedades/residencia-demostracion.md')), { code: 'ENOENT' });
  }
  assert.notEqual(run(dir, 'import-cms-content.mjs', 'missing.json').status, 0);
});
