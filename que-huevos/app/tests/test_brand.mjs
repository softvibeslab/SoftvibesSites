import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { brandData, photoFor, filterMenu } from '../public/assets/brand-content.js';
import { homeMarkup } from '../public/assets/brand-sections.js';

const root = fileURLToPath(new URL('../../', import.meta.url));
const seed = JSON.parse(readFileSync(root + 'app/config/seed.json'));
const before = JSON.stringify(seed.products);
const playa = {branch:'playa'};
assert.equal(filterMenu(seed.products, playa).length, 45);
assert.equal(filterMenu(seed.products, {branch:'tulum'}).length, 57);
assert.ok(photoFor('playa-001', 'playa'));
assert.equal(photoFor('playa-001', 'tulum'), null);
assert.equal(photoFor('tulum-001', 'tulum'), null);
assert.equal(photoFor('missing', 'playa'), null);
assert.equal(filterMenu(seed.products, {...playa, photosOnly:true}).length, 17);
assert.equal(filterMenu(seed.products, {branch:'tulum', photosOnly:true}).length, 0);
assert.equal(filterMenu(seed.products, {...playa, search:'  ENCHILADAS  '})[0].id, 'playa-004');
assert.equal(filterMenu(seed.products, {...playa, search:'platano'})[0].id, 'playa-030');
assert.equal(filterMenu(seed.products, {...playa, search:'burrito', photosOnly:true}).length, 1);
assert.equal(filterMenu(seed.products, {...playa, category:'not-a-category'}).length, 0);
assert.equal(filterMenu(seed.products, {...playa, search:'<script>'}).length, 0);
assert.equal(JSON.stringify(seed.products), before, 'Filtering must not mutate products or prices');
for (const p of brandData.photos) {
  assert.equal(p.branch, 'playa');
  assert.ok(existsSync(root + 'app/public' + p.src), p.src);
  assert.ok(p.width > 0 && p.height > 0);
  assert.ok(![1821172,23666825,1821173,1821357,1821143].includes(p.id), 'Exclude vendor-marked reference images');
  if (p.product_id) assert.ok(seed.products.some(x => x.id === p.product_id && x.branch_ids.includes(p.branch)));
}
assert.ok(brandData.reviews.every(r => r.kind === 'editorial_summary' && r.es && r.en && r.url.startsWith('https://')));
const esc = x => String(x ?? '').replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
for (const lang of ['es','en']) {
  const t = (es,en) => lang === 'en' ? en : es;
  const page = homeMarkup({state:{lang,branch:'playa',data:{products:filterMenu(seed.products,playa),branch:{name:'Playa del Carmen'}}},t,esc,money:x=>'$'+x/100,external:(u,l)=>`<a href="${esc(u)}">${l}</a>`,branchPicker:()=>'',locations:()=>'',socialLinks:()=>'',content:{...seed.content[lang],hero_title:'<script>alert(1)</script>'}});
  assert.ok(!page.includes('<script>alert'), 'CMS title must remain escaped');
  assert.ok(page.includes('&lt;script&gt;'));
  assert.ok(page.includes('id="opiniones"'));
  assert.ok(page.includes('id="visitanos"'));
  assert.ok(!page.includes('undefined'));
}
console.log('Brand checks passed: branch isolation, 17 photo mappings, reference-image exclusion, search, price preservation and ES/EN rendering.');
