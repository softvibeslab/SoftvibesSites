#!/usr/bin/env python3
"""Generate a private review portal and searchable PDF decks using stdlib only."""
import csv,html,json,re,shutil,textwrap
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R/'app/public/entrega';P.mkdir(parents=True,exist_ok=True)
for d in ['docs','data','pdf','assets']: (P/d).mkdir(exist_ok=True)
E=html.escape
CSS='''body{margin:0;background:#f7f3e8;color:#242720;font:16px/1.7 Arial,Helvetica,sans-serif}header,main,footer{max-width:1120px;margin:auto;padding:28px 5vw}header{border-bottom:1px solid #d9d9cb;display:flex;justify-content:space-between;gap:20px;font-size:12px}a{color:inherit;text-underline-offset:4px}h1{font-size:clamp(36px,5vw,64px);line-height:1.03;letter-spacing:-.05em;margin:35px 0}h2{font-size:27px;letter-spacing:-.035em;margin-top:38px}h3{font-size:19px}p,li{max-width:940px}.kicker{font-size:11px;letter-spacing:.15em;color:#a7471e;text-transform:uppercase;font-weight:bold}.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.card{padding:24px;border:1px solid #d9d9cb;border-radius:16px;background:#fffdf8;text-decoration:none}.card h3{margin-top:6px}.card p{font-size:13px}.badge{display:inline-block;background:#dce4c8;border-radius:25px;padding:4px 10px;font-size:10px}.table-wrap{overflow:auto}table{border-collapse:collapse;width:100%;font-size:12px}td,th{padding:12px;border:1px solid #d9d9cb;text-align:left;vertical-align:top}th{background:#dce4c8}pre{overflow:auto;background:#242720;color:#f7f3e8;border-radius:12px;padding:20px;font-size:12px}code{font-size:13px;overflow-wrap:anywhere}blockquote{border-left:4px solid #ffb331;padding:12px 20px}button,.button{display:inline-block;background:#242720;color:#fffdf8;border:0;border-radius:30px;padding:12px 20px;text-decoration:none;cursor:pointer}label{display:flex;flex-direction:column;gap:8px;margin-bottom:20px;font-size:14px}input,select,textarea{padding:13px;border:1px solid #b8bfa5;border-radius:8px;font:inherit;background:#fffdf8;max-width:100%}textarea{width:100%;min-height:220px;box-sizing:border-box}.grid{display:grid;grid-template-columns:1fr 1fr;gap:30px}.result{padding:25px;background:#dce4c8;border-radius:16px}.result strong{font-size:36px;display:block}.note{font-size:12px;color:#686b5f}.diagram{width:100%;height:auto}.banner{padding:20px;background:#ffdfaa;border-radius:12px;margin:25px 0}footer{font-size:11px;color:#686b5f}@media(max-width:700px){.cards,.grid{grid-template-columns:1fr}h1{font-size:40px}header{display:block}td,th{min-width:120px}}@media print{header,footer,.button,button{display:none}body{background:white;font-size:11pt}main{padding:0}h1{font-size:28pt}h2{break-after:avoid}.card,table{break-inside:avoid}}'''
(P/'assets/docs.css').write_text(CSS)
def page(title,body,script=''):
 return f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>{E(title)} · Qué Huevos</title><link rel="stylesheet" href="/entrega/assets/docs.css">{script}</head><body><header><a href="/entrega/">QUÉ HUEVOS / CENTRO DE ENTREGA</a><span>PILOTO DEMO · 14 DIC 2026 · REVISIÓN PRIVADA</span><a href="/admin/">Volver al equipo →</a></header><main>{body}</main><footer>Softvibes · Fuentes y propuestas con estado explícito. Demostración, sin mensajes ni cobros. Los datos de esta instalación no representan resultados comerciales.</footer></body></html>'
def inline(s):
 s=E(s);s=re.sub(r'\[([^]]+)\]\(([^)]+)\)',lambda m:f'<a href="{E(link(m[2]),quote=True)}">{m[1]}</a>',s)
 s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s);s=re.sub(r'`([^`]+)`',r'<code>\1</code>',s);return s
def link(u):
 if u.startswith(('http','mailto:','#')):return u
 basename=Path(u).name
 if basename.endswith('.md'):return '/entrega/docs/'+basename[:-3]+'.html'
 if basename in ['sources.json','knowledge.json','content.csv','content.xlsx','matriz-entrega.csv']:return '/entrega/data/'+basename
 return '#fuentes-locales'
def markdown(text):
 lines=text.splitlines();out=[];i=0;list_type=None
 def close_list():
  nonlocal list_type
  if list_type:out.append('</'+list_type+'>');list_type=None
 while i<len(lines):
  line=lines[i]
  if line.startswith('```'):
   close_list();code=[];i+=1
   while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
   out.append('<pre><code>'+E('\n'.join(code))+'</code></pre>')
  elif line.startswith('|'):
   close_list();rows=[]
   while i<len(lines) and lines[i].startswith('|'):
    row=lines[i].strip('|').split('|')
    if not all(re.fullmatch(r'\s*:?-+:?\s*',v) for v in row):rows.append(row)
    i+=1
   out.append('<div class="table-wrap"><table>'+''.join('<tr>'+''.join(('<th>' if j==0 else '<td>')+inline(c.strip())+('</th>' if j==0 else '</td>') for c in row)+'</tr>' for j,row in enumerate(rows))+'</table></div>');continue
  elif re.match(r'^#{1,4} ',line):
   close_list();n=len(line.split(' ')[0]);out.append(f'<h{n}>'+inline(line[n+1:])+f'</h{n}>')
  elif re.match(r'^(?:- |\d+\. )',line):
   typ='ul' if line.startswith('- ') else 'ol'
   if list_type!=typ:close_list();out.append('<'+typ+'>');list_type=typ
   out.append('<li>'+inline(re.sub(r'^(?:- |\d+\. )','',line))+'</li>')
  elif line.strip():
   close_list();paragraph=[line]
   while i+1<len(lines) and lines[i+1].strip() and not re.match(r'^(?:#|\||```|- |\d+\. )',lines[i+1]):i+=1;paragraph.append(lines[i])
   out.append('<p>'+inline(' '.join(paragraph))+'</p>')
  else:close_list()
  i+=1
 close_list();return '\n'.join(out)

def pdf_deck(source,target):
 """One PDF page per H2 section; real text objects, no rasterized text."""
 sections=re.split(r'(?m)^## ',source.read_text());pages=[]
 for n,section in enumerate(sections):
  lines=section.strip().splitlines();title=lines[0].lstrip('# ').strip();body=' '.join(l.strip() for l in lines[1:] if l.strip())
  body=re.sub(r'\[([^]]+)\]\([^)]*\)',r'\1',body).replace('**','').replace('`','')
  cmd=['0.969 0.953 0.910 rg 0 0 595 842 re f','0.141 0.153 0.125 rg 0 770 595 72 re f']
  def txt(x,y,text,size=12,bold=False,color='0.141 0.153 0.125'):
   text=text.replace('→','>');hexstr=text.encode('cp1252',errors='replace').hex().upper();cmd.append(f'{color} rg BT /F{2 if bold else 1} {size} Tf 1 0 0 1 {x} {y} Tm <{hexstr}> Tj ET')
  txt(45,799,'QUE HUEVOS / SOFTVIBES',11,True,'1 1 1');txt(45,728,'PILOTO DEMO · 14 DIC 2026',10,True,'0.7 0.3 0.1')
  y=660
  for line in textwrap.wrap(title,width=24):txt(45,y,line,36,True);y-=43
  y-=35
  for line in textwrap.wrap(body,width=76):
   if y<95:raise ValueError('PDF deck page exceeds available height')
   txt(45,y,line,13);y-=22
  cmd.append('1 0.702 0.192 rg 45 55 505 5 re f');txt(45,35,'REVISION PRIVADA · DEMOSTRACIÓN',9);txt(530,35,str(n+1),10,True)
  pages.append('\n'.join(cmd).encode())
 objs=[None,None,b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>'];kids=[]
 for stream in pages:
  pageid=len(objs)+1;contentid=pageid+1;kids.append(pageid)
  objs.append(f'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {contentid} 0 R >>'.encode());objs.append(b'<< /Length '+str(len(stream)).encode()+b' >>\nstream\n'+stream+b'\nendstream')
 objs[0]=b'<< /Type /Catalog /Pages 2 0 R >>';objs[1]=('<< /Type /Pages /Kids ['+' '.join(f'{k} 0 R' for k in kids)+f'] /Count {len(kids)} >>').encode()
 data=b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n';offsets=[0]
 for i,obj in enumerate(objs,1):offsets.append(len(data));data+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
 xref=len(data);data+=f'xref\n0 {len(objs)+1}\n0000000000 65535 f \n'.encode()+b''.join(f'{o:010d} 00000 n \n'.encode() for o in offsets[1:]);data+=f'trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n'.encode();target.write_bytes(data)

def build():
 docs=sorted((R/'docs').glob('[0-9][0-9]-*.md'))+sorted((R/'docs/specs').glob('SPEC-*.md'))+sorted((R/'entregables').glob('*.md'))+sorted((R/'research/digital-footprint/sources').glob('*.md'))+sorted((R/'research/digital-footprint/findings').glob('*.md'))
 if (R/'docs/qa.md').exists():docs.append(R/'docs/qa.md')
 for source in docs:
  text=source.read_text();title=text.splitlines()[0].lstrip('# ');body=markdown(text)
  (P/'docs'/(source.stem+'.html')).write_text(page(title,body))
  if source.stem.startswith('presentacion-'):pdf_deck(source,P/'pdf'/(source.stem+'.pdf'))
 for source in [R/'research/sources.json',R/'research/knowledge.json',R/'entregables/matriz-entrega.csv',R/'factory/exports/content.csv',R/'factory/exports/content.xlsx']:
  shutil.copyfile(source,P/'data'/source.name)
 items=json.loads((R/'registry/artifacts.json').read_text())['items']
 table='<div class="table-wrap"><table><tr><th>Familia</th><th>Estado</th><th>Evidencia</th><th>Límite</th></tr>'+''.join(f'<tr><td>{E(x["family_id"])} · {E(x["family"])}</td><td>{E(x["status"])}</td><td><code>{E(x["path"])}</code></td><td>{E(x["limit"])}</td></tr>' for x in items)+'</table></div>'
 (P/'matriz.html').write_text(page('Matriz de 33 familias','<h1>Qué se entrega.<br>Qué falta activar.</h1><p>33 familias trazadas con evidencia. Implementado en demo no significa operativo comercialmente.</p>'+table))
 groups=[('01-diagnostico','Diagnóstico','Fuentes, hallazgos y límites'),('02-diseno','Diseño','Identidad y dos recorridos'),('03-plan','Plan de seis semanas','Hitos, responsables y aceptación'),('04-arquitectura','Arquitectura','Una instancia, dos sedes y roles'),('05-workflows','Workflows y herramientas','Proceso replicable con evidencias'),('06-manual','Manual de operación','Arranque, roles y respaldos'),('07-propuesta-alcance','Propuesta','Alcance modular, sin precio inventado'),('08-antes-despues','Antes y después','Comparación con hipótesis medibles'),('09-informe-ejecutivo','Informe ejecutivo','Alcance, hallazgos y decisiones'),('10-despliegue','Despliegue','Publicación y comprobaciones del servidor'),('11-rediseno-marca','Rediseño y reputación','Fotos, reseñas y criterios de marca'),('qa','QA y límites','Pruebas ejecutadas y pendientes')]
 cards=''.join(f'<a class="card" href="docs/{slug}.html"><span class="kicker">DOCUMENTO</span><h3>{title} ↗</h3><p>{desc}</p></a>' for slug,title,desc in groups)
 decks=''.join(f'<article class="card"><h3>{label}</h3><p><a href="docs/presentacion-{slug}.html">Leer presentación</a> · <a href="pdf/presentacion-{slug}.pdf">PDF</a></p></article>' for slug,label in [('ejecutiva','Para dirección'),('tecnica','Para implementación'),('operativa','Para el equipo')])
 speclinks=''.join(f'<li><a href="docs/{s.stem}.html">{E(s.read_text().splitlines()[0].lstrip("# "))}</a></li>' for s in sorted((R/'docs/specs').glob('SPEC-*.md')))
 body=f'<span class="kicker">QUE HUEVOS / ENTREGA WHITE LABEL</span><h1>De una buena mañana<br>a un sistema que se puede repetir.</h1><p>Análisis, diseño, planificación, diez SPECS y un piloto local para clientes del restaurante y expansión por licencias.</p><div class="banner">102 productos curados · 2 sedes documentales · 33 familias de artefactos · Sin mensajes o cobros reales. Las cifras de operación son solo las de esta instalación de prueba.</div><div class="cards">{cards}</div><h2>Presentaciones</h2><div class="cards">{decks}</div><h2>Herramientas de revisión</h2><div class="cards"><a class="card" href="matriz.html"><h3>Matriz de 33 familias ↗</h3><p>Madurez y límites por artefacto</p></a><a class="card" href="simulador.html"><h3>Simulador de hipótesis ↗</h3><p>Escenarios, no pronósticos</p></a><a class="card" href="brief-builder.html"><h3>Constructor de briefs ↗</h3><p>Reglas locales, sin IA conectada</p></a></div><h2>SPECS</h2><ul>{speclinks}</ul><h2>Fuentes editables y contenido</h2><p><a href="data/content.xlsx">Calendario XLSX</a> · <a href="data/content.csv">CSV editorial</a> · <a href="data/matriz-entrega.csv">Matriz de entrega CSV</a> · <a href="docs/content-kit.html">Kit de copy</a> · <a href="docs/cuestionario-validacion.html">Cuestionario del negocio</a> · <a href="docs/asistente-marca.html">Contrato del asistente</a></p><p id="fuentes-locales"><a href="data/sources.json">Registro de fuentes</a> · <a href="data/knowledge.json">Hechos y pendientes</a> · <a href="/media-hub/">Medios y menús</a></p><p class="note">Los fuentes Markdown, scripts, configuración y pruebas se entregan en el proyecto y ZIP; nunca se sirve su raíz completa como directorio público.</p>'
 (P/'index.html').write_text(page('Centro de entrega',body))
 (P/'simulador.html').write_text(page('Simulador de hipótesis','<span class="kicker">ESCENARIO ELEGIDO POR EL USUARIO</span><h1>Explora posibilidades.<br>No confundas hipótesis con resultados.</h1><div class="banner">Los valores iniciales son ejemplos ficticios. No hay baseline de ventas ni promesa de retorno. No se calcula valor de una licencia.</div><div class="grid"><form id="simulator"><label>Visitas mensuales al menú<input name="visits" type="number" min="0" max="1000000" value="1000"></label><label>Conversión hipotética a pedido (%)<input name="conversion" type="number" min="0" max="100" step=".1" value="2"></label><label>Ticket hipotético MXN<input name="ticket" type="number" min="0" max="100000" value="250"></label><label>Visitas a licencias<input name="b2bVisits" type="number" min="0" max="1000000" value="200"></label><label>Tasa hipotética de solicitud (%)<input name="b2bRate" type="number" min="0" max="100" step=".1" value="1"></label><button>Calcular escenario</button></form><div class="result" id="sim-result" aria-live="polite"></div></div><p class="note">Importe bruto antes de costos, impuestos, comisiones, cancelaciones y reembolsos. No permite inferir margen, ROI o aperturas. Registrar supuestos y validar con datos reales.</p>','<script src="/entrega/assets/tools.js" defer></script>'))
 (P/'brief-builder.html').write_text(page('Constructor editorial','<span class="kicker">ASISTENTE POR REGLAS · SIN PUBLICACIÓN</span><h1>Un brief claro<br>antes de crear una pieza.</h1><form id="brief-builder"><div class="grid"><label>Sede<select name="branch"><option>Playa del Carmen</option><option>Tulum</option></select></label><label>Objetivo<select name="goal"><option>Consultar menú</option><option>Encontrar ubicación</option><option>Explorar licencia</option></select></label><label>Canal<select name="channel"><option>Instagram</option><option>TikTok</option><option>Facebook</option></select></label><label>Formato<select name="format"><option>Carrusel</option><option>Video vertical</option><option>Historia</option></select></label></div><button>Preparar brief</button></form><h2>Borrador editable</h2><textarea id="brief-output" aria-label="Brief generado"></textarea><p class="note">No es un modelo conectado. No consulta redes, genera imágenes ni publica. Verifica fuente, sede, vigencia, derechos y CTA antes de aprobar.</p>','<script src="/entrega/assets/tools.js" defer></script>'))
 (P/'assets/tools.js').write_text('''const sim=document.querySelector('#simulator');function calculate(){const f=new FormData(sim);const n=k=>Number(f.get(k));const orders=n('visits')*n('conversion')/100,leads=n('b2bVisits')*n('b2bRate')/100;document.querySelector('#sim-result').innerHTML='<p>Pedidos hipotéticos</p><strong>'+orders.toFixed(1)+'</strong><p>Importe bruto hipotético</p><strong>'+new Intl.NumberFormat('es-MX',{style:'currency',currency:'MXN'}).format(orders*n('ticket'))+'</strong><p>Solicitudes B2B hipotéticas</p><strong>'+leads.toFixed(1)+'</strong><p>No son ventas ni oportunidades reales.</p>';}if(sim){sim.addEventListener('submit',e=>{e.preventDefault();calculate();});calculate();}const form=document.querySelector('#brief-builder');if(form)form.addEventListener('submit',e=>{e.preventDefault();const f=Object.fromEntries(new FormData(form));document.querySelector('#brief-output').value=['BRIEF · QUÉ HUEVOS · BORRADOR','Sede: '+f.branch,'Objetivo: '+f.goal,'Canal / formato: '+f.channel+' / '+f.format,'Estructura: situación de la audiencia → dato verificado de la sede → una acción clara.','Fuente: '+(f.goal==='Explorar licencia'?'web oficial de licencias; no prometer ROI ni territorios':'menú y ubicación oficiales de '+f.branch),'Activo: fotografía propia autorizada; no usar imágenes de otra sede.','CTA: '+f.goal+'.','Métrica: clic o solicitud verificable; no atribuir ventas externas.','Aprobación: responsable de marca. Publicación: pendiente.'].join('\\n');});''')
 (R/'analisis').mkdir(exist_ok=True);(R/'analisis/index.html').write_text(page('Diagnóstico',markdown((R/'docs/01-diagnostico.md').read_text())))
 manifest=json.loads((R/'media-hub/data/manifest.json').read_text())
 media='<h1>Medios y menús.<br>Con origen y límites.</h1><p>Consulta: 14-dic-2026. 36 imágenes en el Media Hub y cuatro PDF. La galería reúne nueve vistas del lugar, ocho añadidas en la investigación de huella digital. 21 fotos de catálogo se usan en la web; cinco imágenes referenciales se conservan solo como evidencia privada. Derechos de explotación comercial pendientes de revisión.</p><div class="cards">'
 for item in manifest['items']:
  for asset in item['assets']:
   status='Referencial: excluida del sitio' if item.get('visual_review')=='reference_image_excluded' else 'Fuente pública · revisión comercial pendiente'
   media+=f'<article class="card"><img src="/media-hub/{E(asset["local_path"])}" alt="{E(item["alt"])}" loading="lazy" style="width:100%;height:230px;object-fit:contain"><h3>{E(item["alt"])}</h3><span class="badge">{E(status)}</span><p><a href="{E(item["post_url"])}" target="_blank" rel="noopener noreferrer">Ver fuente ↗</a></p></article>'
 for branch in ['playa','tulum']:
  for lang in ['es','en']:media+=f'<a class="card" href="/media-hub/media/{branch}-{lang}.pdf"><h3>Menú {branch.title()} · {lang.upper()} ↗</h3><p>PDF de fuente oficial. Confirmar vigencia.</p></a>'
 media+='</div><p><a href="/entrega/data/sources.json">Fuentes y hashes</a> · <a href="/entrega/docs/01-diagnostico.html">Cobertura de redes y contradicciones</a></p>'
 (R/'media-hub/index.html').write_text(page('Media Hub',media))
 print(json.dumps({'rendered_docs':len(docs),'pdf_decks':3,'families':len(items),'portal':'app/public/entrega/index.html'}))
if __name__=='__main__':build()
