import assert from 'node:assert/strict';
import {readFileSync, existsSync} from 'node:fs';
import vm from 'node:vm';
import {placeData, branchUrl, venuePhotos, galleryCards, experienceMarkup, locationCards, channelsMarkup, licenseContextMarkup, officialOrderMarkup} from '../public/assets/place-sections.js';
import {photoFor} from '../public/assets/brand-content.js';

const seed=JSON.parse(readFileSync(new URL('../config/seed.json',import.meta.url)));
assert.equal(venuePhotos().length,9);
assert.equal(venuePhotos('playa').length,8);
assert.equal(venuePhotos('tulum').length,1);
assert.equal(venuePhotos('unknown').length,0);
assert.equal(photoFor(null,'playa'),null,'Unmapped atmosphere photos must never become product images');
assert.equal(branchUrl('https://example.com/menu/?branch=playa&preview=global#menu','tulum'),'/menu/?branch=tulum&preview=global#menu');
assert.throws(()=>branchUrl('https://example.com/','other'));
assert.equal(placeData.branches.tulum.whatsapp,null);
assert.notEqual(placeData.branches.tulum.rappi,placeData.branches.playa.rappi);
for(const p of placeData.photos){
 assert.ok(existsSync(new URL('../public'+p.src,import.meta.url)),p.src);
 assert.ok(p.width>0&&p.height>0&&p.es&&p.en&&p.url.startsWith('https://'));
 if(p.archive)assert.ok(p.date_es.includes('2018')&&p.date_en.includes('2018'));
}
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
for(const lang of ['es','en']){
 const t=(es,en)=>lang==='es'?es:en,external=(u,l)=>`<a href="${esc(u)}">${l}</a>`,ctx={t,esc,external};
 const gallery=galleryCards(venuePhotos('tulum'),ctx);
 assert.ok(!gallery.includes('playa-'));
 assert.equal((gallery.match(/data-gallery=/g)||[]).length,1);
 for(const html of [experienceMarkup(ctx),locationCards(ctx,seed.branches),channelsMarkup(ctx,seed.branches),licenseContextMarkup(ctx),officialOrderMarkup(ctx,'tulum')]){
  assert.ok(!html.includes('undefined'));
  assert.ok(!html.includes('NaN'));
 }
 const order=officialOrderMarkup(ctx,'tulum');
 assert.ok(order.includes('1930419602'));
 assert.ok(!order.includes('529841696983'));
 const injected=galleryCards([{...placeData.photos[0],es:'<script>x</script>',en:'<script>x</script>'}],ctx);
 assert.ok(!injected.includes('<script>'));
}

// Execute the actual branch transition against asynchronous failure and overlapping clicks.
const app=readFileSync(new URL('../public/assets/app.js',import.meta.url),'utf8');
const select=app.slice(app.indexOf('async function selectBranch('),app.indexOf('\nfunction openGallery('));
const initial=()=>({branch:'playa',lang:'es',cart:[{product_id:'playa-001'}],data:{branch:{id:'playa'}},category:'food',search:'egg',photosOnly:true});
const writes=[];let fail=true,release;
const context=vm.createContext({branchLoading:false,state:initial(),api:async()=>{if(fail)throw Error('offline');await new Promise(resolve=>release=resolve);return {branch:{id:'tulum'}};},sessionStorage:{setItem:(...x)=>writes.push(x)},history:{replaceState:(_a,_b,url)=>writes.push(['url',url])},location:{href:'https://example.com/menu/?branch=playa'},branchUrl,saveCart:()=>writes.push(['cart']),track:()=>{},render:async()=>writes.push(['render'])});
vm.runInContext(select,context);
await assert.rejects(context.selectBranch('tulum'),/offline/);
assert.equal(context.state.branch,'playa');
assert.equal(context.state.cart.length,1);
assert.equal(writes.length,0,'Failed load must not alter URL, cart or stored branch');
assert.equal(context.branchLoading,false);
fail=false;
const pending=context.selectBranch('tulum');
await context.selectBranch('playa');
release();await pending;
assert.equal(context.state.branch,'tulum');
assert.equal(context.state.cart.length,0);
assert.equal(context.state.search,'');
assert.ok(writes.some(x=>x[0]==='url'&&x[1]==='/menu/?branch=tulum'));
assert.equal(context.branchLoading,false);
console.log('Venue checks passed: 9 images, branch filters, ES/EN pages, safe captions, official-channel isolation, URL persistence and failed/concurrent branch switching.');
