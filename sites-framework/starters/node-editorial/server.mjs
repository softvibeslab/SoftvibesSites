import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const ROOT=path.dirname(fileURLToPath(import.meta.url));
const MAX_BODY=65536,TTL=8*60*60*1000;
const demo={schema_version:'1.0',project_id:'estudio-demo',brand:{name:'Estudio Demo',tagline:'Servicios con claridad',description:'Una demostración ficticia para preparar tu próximo sitio.',accent:'#136f63'},niche:'professional-services',locale:'es-MX',timezone:'America/Mexico_City',currency:'MXN',domain:'https://example.com',demo:true,contact:{email:'',whatsapp:''},conversion:{label:'Preparar consulta',goal:'consultation'},offers:[{id:'diagnostico',title:'Diagnóstico',description:'Revisa prioridades y próximos pasos.',price:null}],faq:[{question:'¿Cómo comenzar?',answer:'Define el alcance y confirma los datos antes de publicar.'}],findings:[],starter:'node-editorial',modules:[]};
class HttpError extends Error{constructor(status,message){super(message);this.status=status}}
const fail=(status,message)=>{throw new HttpError(status,message)};
const clone=x=>structuredClone(x);
function string(value,max,optional=false){if(typeof value!=='string'||value.length>max||(!optional&&!value.trim()))fail(422,'Contenido inválido o demasiado largo.');return value.trim()}
export function validate(input){
 if(!input||typeof input!=='object'||Array.isArray(input))fail(422,'Contenido inválido.');
 const c=clone(demo),b=input.brand||{},contact=input.contact||{};if(typeof b!=='object'||Array.isArray(b)||typeof contact!=='object'||Array.isArray(contact))fail(422,'Contenido inválido.');
 for(const [k,max]of [['name',100],['tagline',180],['description',2000]])c.brand[k]=string(b[k],max);
 if(!/^#[0-9a-fA-F]{6}$/.test(b.accent))fail(422,'Color inválido.');c.brand.accent=b.accent;
 c.contact={email:string(contact.email??'',200,true),whatsapp:string(contact.whatsapp??'',15,true)};
 if(c.contact.email&&!/^[A-Za-z0-9.!#$%&'*+\/=^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/.test(c.contact.email))fail(422,'Correo inválido.');
 if(c.contact.whatsapp&&!/^\d{7,15}$/.test(c.contact.whatsapp))fail(422,'WhatsApp inválido.');
 c.conversion.label=string(input.conversion?.label,100);c.demo=input.demo;
 if(typeof c.demo!=='boolean')fail(422,'Indica si el sitio es demostrativo.');
 c.currency=string(input.currency??'MXN',3);if(!/^[A-Z]{3}$/.test(c.currency))fail(422,'Moneda inválida.');
 for(const key of ['offers','faq'])if(!Array.isArray(input[key])||input[key].length>12)fail(422,'Máximo 12 ofertas y preguntas.');
 const ids=new Set();c.offers=input.offers.map(o=>{if(!o||typeof o!=='object'||Array.isArray(o))fail(422,'Oferta inválida.');const id=string(o.id,80);if(!/^[a-zA-Z0-9_-]+$/.test(id)||ids.has(id))fail(422,'ID de oferta inválido o duplicado.');ids.add(id);const price=o.price??null;if(price!==null&&(typeof price!=='number'||!Number.isFinite(price)||price<0||price>1e9))fail(422,'Precio inválido.');return{id,title:string(o.title,180),description:string(o.description,2000),price}});
 c.faq=input.faq.map(q=>{if(!q||typeof q!=='object'||Array.isArray(q))fail(422,'Pregunta inválida.');return {question:string(q.question,180),answer:string(q.answer,2000)}});return c;
}
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function render(c,preview){const url=c.contact.whatsapp?'https://wa.me/'+c.contact.whatsapp:c.contact.email?'mailto:'+encodeURIComponent(c.contact.email):'';return `<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="${esc(c.brand.description)}">${c.demo||preview?'<meta name="robots" content="noindex,nofollow">':''}<title>${esc(c.brand.name)}</title><link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="/theme.css${preview?'?preview=1':''}"></head><body><main><header><strong>${esc(c.brand.name)}</strong><span class="tag">${preview?'Vista previa privada':'Servicios'}</span></header>${preview?'<p class="notice">Borrador privado. Esta versión todavía no está publicada.</p>':''}${c.demo?'<p class="notice">Demostración ficticia. Sustituye y confirma los datos antes de usar este sitio comercialmente.</p>':''}<section class="hero"><p class="tag">${esc(c.brand.name)}</p><h1>${esc(c.brand.tagline)}</h1><p class="lead">${esc(c.brand.description)}</p>${url?`<a class="button" href="${esc(url)}">${esc(c.conversion.label)}</a>`:'<p class="muted">El canal de contacto todavía está por confirmar.</p>'}</section><section><h2>Cómo podemos ayudarte</h2><div class="grid">${c.offers.map(o=>`<article class="card"><h3>${esc(o.title)}</h3><p>${esc(o.description)}</p>${o.price===null?'':`<strong>${esc(o.price.toLocaleString('es-MX',{style:'currency',currency:c.currency}))}</strong>`}</article>`).join('')}</div></section>${c.faq.length?`<section><h2>Preguntas frecuentes</h2>${c.faq.map(q=>`<details><summary>${esc(q.question)}</summary><p>${esc(q.answer)}</p></details>`).join('')}</section>`:''}<footer>${esc(c.brand.name)}</footer></main></body></html>`}

export function createServer(options={}){
 const host=options.host??process.env.HOST??'127.0.0.1',port=options.port??Number(process.env.PORT??4188);
 const local=['127.0.0.1','localhost','::1'].includes(host);const configuredOrigin=options.origin??process.env.PUBLIC_ORIGIN??'';
 if(configuredOrigin&&new URL(configuredOrigin).origin!==configuredOrigin)throw new Error('PUBLIC_ORIGIN debe ser un origen sin ruta.');
 if((!local||configuredOrigin)&&!configuredOrigin.startsWith('https://'))throw new Error('Fuera del modo local se requiere PUBLIC_ORIGIN HTTPS.');
 const dir=path.resolve(options.dataDir??process.env.CMS_DATA_DIR??path.join(ROOT,'.local-data'));
 if(dir===path.join(ROOT,'public')||dir.startsWith(path.join(ROOT,'public')+path.sep))throw new Error('Los datos deben estar fuera de public/.');
 fs.mkdirSync(dir,{recursive:true,mode:0o700});const file=path.join(dir,'state.json');
 if(fs.existsSync(file)&&fs.lstatSync(file).isSymbolicLink())throw new Error('state.json no puede ser un enlace simbólico.');
 let db;if(fs.existsSync(file)){db=JSON.parse(fs.readFileSync(file,'utf8'));if(db.version!==1||!Number.isSafeInteger(db.revision)||!Array.isArray(db.history))throw new Error('Almacenamiento inválido.');validate(db.draft);validate(db.published)}else{
  const source=options.projectFile??process.env.CMS_PROJECT_FILE??path.join(ROOT,'..','project.json');const seed=fs.existsSync(source)?validate(JSON.parse(fs.readFileSync(source,'utf8'))):clone(demo);db={version:1,revision:1,publishedRevision:1,draft:seed,published:clone(seed),auth:null,history:[]};
 }
 if(configuredOrigin&&!db.auth)throw new Error('Crea primero tu contraseña en modo local antes de exponer el servidor.');
 let lock;try{lock=fs.openSync(path.join(dir,'server.lock'),'wx',0o600);fs.writeSync(lock,String(process.pid))}catch{throw new Error('Directorio ocupado. Si el proceso terminó, comprueba su PID antes de retirar server.lock.');}
 const unlock=()=>{if(lock!==undefined){fs.closeSync(lock);lock=undefined;fs.unlinkSync(path.join(dir,'server.lock'))}};
 function save(next){const tmp=file+'.tmp';fs.writeFileSync(tmp,JSON.stringify(next),{mode:0o600});fs.renameSync(tmp,file);db=next}
 try{if(!fs.existsSync(file))save(db)}catch(e){unlock();throw e}
 const sessions=new Map(),attempts=new Map();let origin=configuredOrigin;
 function token(){return crypto.randomBytes(32).toString('hex')}
 function session(req,res,create=true){const sid=(req.headers.cookie||'').split(';').map(x=>x.trim()).find(x=>x.startsWith('cms_session='))?.slice(12);let s=sessions.get(sid);if(s&&s.expires<Date.now()){sessions.delete(sid);s=null}if(!s&&create){for(const[k,v]of sessions)if(v.expires<Date.now())sessions.delete(k);if(sessions.size>=1000)sessions.delete(sessions.keys().next().value);s={id:token(),csrf:token(),authenticated:false,expires:Date.now()+TTL};sessions.set(s.id,s);res.setHeader('Set-Cookie',`cms_session=${s.id}; Path=/; HttpOnly; SameSite=Strict; Max-Age=28800${configuredOrigin?'; Secure':''}`)}return s}
 function authenticated(req,res){const s=session(req,res,false);if(!s?.authenticated)fail(401,'Inicia sesión.');return s}
 function view(){return{content:db.draft,revision:db.revision,publishedRevision:db.publishedRevision,history:db.history.map(({id,revision,at,action})=>({id,revision,at,action}))}}
 function revise(body){if(!Number.isSafeInteger(body.revision)||body.revision!==db.revision)fail(409,'El contenido cambió. Recarga antes de continuar; conserva tus cambios aparte si los necesitas.')}
 function mutate(action,content,publish=false){const n=clone(db);n.history.unshift({id:token(),revision:n.revision,at:new Date().toISOString(),action:'antes de '+action,content:clone(n.draft)});n.history=n.history.slice(0,20);n.revision++;if(content)n.draft=content;if(publish){n.published=clone(n.draft);n.publishedRevision=n.revision}save(n);return view()}
 async function body(req){if(req.headers['content-type']?.split(';')[0]!=='application/json')fail(415,'Se requiere JSON.');let size=0,chunks=[];for await(const chunk of req){size+=chunk.length;if(size>MAX_BODY)fail(413,'Solicitud demasiado grande.');chunks.push(chunk)}try{const v=JSON.parse(Buffer.concat(chunks).toString());if(!v||typeof v!=='object'||Array.isArray(v))fail(400,'JSON inválido.');return v}catch(e){if(e instanceof HttpError)throw e;fail(400,'JSON inválido.')}}
 const server=http.createServer(async(req,res)=>{const send=(status,value,type='application/json; charset=utf-8')=>{res.writeHead(status,{'Content-Type':type});res.end(type.startsWith('application/json')?JSON.stringify(value):value)};
  res.setHeader('Cache-Control','no-store');res.setHeader('X-Content-Type-Options','nosniff');res.setHeader('Referrer-Policy','same-origin');res.setHeader('X-Frame-Options','DENY');res.setHeader('Content-Security-Policy',"default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'");
  try{
   if(req.headers.host!==new URL(origin).host)fail(403,'Host no permitido.');const u=new URL(req.url,origin);const p=u.pathname;
   if(req.method==='GET'){
    if(p==='/api/session'){const s=session(req,res);return send(200,{authenticated:s.authenticated,needsSetup:!db.auth,csrf:s.csrf})}
    if(p==='/api/state'){authenticated(req,res);return send(200,view())}
    if(p==='/api/health')return send(200,{ok:true});
    if(p==='/theme.css'){const preview=u.searchParams.get('preview')==='1';if(preview)authenticated(req,res);return send(200,':root{--brand-accent:'+(preview?db.draft:db.published).brand.accent+'}', 'text/css; charset=utf-8')}
    if(p==='/'||p==='/preview/'){if(p==='/preview/')authenticated(req,res);return send(200,render(p==='/'?db.published:db.draft,p!=='/'),'text/html; charset=utf-8')}
    const allowed={'/admin/':['admin.html','text/html; charset=utf-8'],'/admin/app.js':['app.js','text/javascript; charset=utf-8'],'/styles.css':['styles.css','text/css; charset=utf-8']};if(allowed[p]){const[f,t]=allowed[p];return send(200,fs.readFileSync(path.join(ROOT,'public',f)),t)}
    fail(404,'No encontrado.');
   }
   if(!['POST','PUT'].includes(req.method))fail(405,'Método no permitido.');
   if(req.headers.origin!==origin)fail(403,'Origen no permitido.');const s=session(req,res,false);if(!s||req.headers['x-csrf-token']!==s.csrf)fail(403,'Sesión o CSRF inválido.');const b=await body(req);
   if(req.method==='POST'&&['/api/setup','/api/login'].includes(p)){
    const ip=req.socket.remoteAddress;let rate=attempts.get(ip);if(!rate||rate.until<Date.now())rate={count:0,until:Date.now()+600000};if(rate.count>=8)fail(429,'Demasiados intentos; espera diez minutos.');rate.count++;attempts.set(ip,rate);const password=string(b.password,128);if(password.length<12)fail(422,'La contraseña necesita al menos 12 caracteres.');
    if(p==='/api/setup'){if(db.auth)fail(409,'El acceso inicial ya está cerrado.');if(configuredOrigin||!local)fail(403,'El acceso inicial solo se configura localmente.');const salt=token();const n=clone(db);n.auth={salt,hash:crypto.scryptSync(password,salt,64).toString('hex')};save(n)}else{if(!db.auth||!crypto.timingSafeEqual(crypto.scryptSync(password,db.auth.salt,64),Buffer.from(db.auth.hash,'hex')))fail(401,'Credenciales incorrectas.')}
    attempts.delete(ip);sessions.delete(s.id);const next={id:token(),csrf:token(),authenticated:true,expires:Date.now()+TTL};sessions.set(next.id,next);res.setHeader('Set-Cookie',`cms_session=${next.id}; Path=/; HttpOnly; SameSite=Strict; Max-Age=28800${configuredOrigin?'; Secure':''}`);return send(200,{csrf:next.csrf,authenticated:true});
   }
   authenticated(req,res);
   if(p==='/api/logout'&&req.method==='POST'){sessions.delete(s.id);res.setHeader('Set-Cookie',`cms_session=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0${configuredOrigin?'; Secure':''}`);return send(200,{ok:true})}
   if(p==='/api/state'&&req.method==='PUT'){revise(b);return send(200,mutate('guardar',validate(b.content)))}
   if(p==='/api/publish'&&req.method==='POST'){revise(b);return send(200,mutate('publicar',null,true))}
   if(p==='/api/restore'&&req.method==='POST'){revise(b);const h=db.history.find(x=>x.id===b.historyId);if(!h)fail(404,'Versión no disponible.');return send(200,mutate('restaurar',clone(h.content)))}
   fail(404,'No encontrado.');
  }catch(e){if(!res.headersSent)send(e.status||500,{error:e.status?e.message:'Error interno; consulta el proceso del servidor.'});else res.end();if(!e.status)console.error('Error interno:',e.name)}
 });
 server.requestTimeout=10000;server.headersTimeout=10000;server.on('close',unlock);server.on('error',unlock);
 return{server,start(){return new Promise((resolve,reject)=>{server.once('error',reject);server.listen(port,host,()=>{origin=configuredOrigin||`http://${host.includes(':')?'['+host+']':host}:${server.address().port}`;resolve(origin)})})}};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){try{const app=createServer();const origin=await app.start();console.log('CMS disponible en '+origin+'/admin/');for(const signal of ['SIGINT','SIGTERM'])process.once(signal,()=>app.server.close(()=>process.exit(0)))}catch(e){console.error(e.message);process.exitCode=1}}
