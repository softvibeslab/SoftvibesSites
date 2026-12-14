#!/usr/bin/env python3
"""Build a local documentation catalog from the files actually included."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    items = []
    for category, folder, pattern in [('Skill', 'skills', '*/SKILL.md'), ('Workflow', 'workflows', '*.md'), ('Plantilla', 'templates', '*'), ('Conocimiento', 'knowledge', '*.md'), ('Starter', 'starters', '*/README.md'), ('Módulo · receta', 'modules', '*/README.md'), ('Guía', 'docs', '*.md')]:
        for p in sorted((ROOT / folder).glob(pattern)):
            if not p.is_file():
                continue
            text = p.read_text(encoding='utf-8')
            title = next((line[2:] for line in text.splitlines() if line.startswith('# ')), p.stem)
            items.append({'category': category, 'title': title, 'path': p.relative_to(ROOT).as_posix()})
    cards = ''.join(f'<a class="item" data-category="{html.escape(x["category"])}" href="{html.escape(x["path"])}"><span>{html.escape(x["category"])}</span><h2>{html.escape(x["title"])}</h2><small>{html.escape(x["path"])}</small></a>' for x in items)
    options = ''.join(f'<option>{html.escape(c)}</option>' for c in sorted({i['category'] for i in items}))
    text = '''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Sites Framework · Biblioteca</title><style>
:root{font:16px system-ui;color:#203329;background:#f5f3ec}*{box-sizing:border-box}body{margin:0}main{width:min(1200px,calc(100% - 40px));margin:60px auto}header{border-bottom:1px solid #ccd6cd;padding-bottom:32px;margin-bottom:32px}h1{font:clamp(44px,6vw,80px)/1 Georgia,serif;letter-spacing:-.05em;margin:20px 0}p{max-width:780px;line-height:1.7}.badge,small{font-size:12px;color:#4b6655}nav{display:flex;gap:20px;flex-wrap:wrap}nav a{color:inherit}.controls{display:flex;gap:16px;margin:32px 0}input,select{font:inherit;padding:16px;border:1px solid #b6c6b8;background:white;border-radius:4px}input{flex:1;min-width:0}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:16px}.item{display:block;padding:24px;border:1px solid #c8d4ca;color:inherit;text-decoration:none;background:#ffffff70}.item:hover{background:#fff;border-color:#336e53}.item span{font-size:11px;text-transform:uppercase;letter-spacing:.1em;color:#3a6950}.item h2{font-size:20px;line-height:1.3;font-weight:550}.item small{overflow-wrap:anywhere}a:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #136f63;outline-offset:3px}[hidden]{display:none}.note{margin:40px 0;font-size:13px;color:#4b6655}@media(max-width:550px){.controls{flex-direction:column}}
</style></head><body><main><header><span class="badge">WHITE LABEL · DOCUMENTACIÓN LOCAL · V1.0.0</span><h1>Un método.<br>Muchas posibilidades.</h1><p>Skills, workflows, plantillas y código para pasar de una investigación con evidencia a una entrega verificable. Cada proyecto conserva su identidad y su información.</p><nav><a href="README.md">Empezar</a><a href="docs/AGENT-INSTALL.md">Usar con Hermes</a><a href="docs/QUICKSTART.md">Crear una demo</a><a href="docs/VALIDATION.md">Verificación</a></nav></header><label for="search">Buscar en el ecosistema</label><div class="controls"><input id="search" type="search" placeholder="Evidencia, contenido, CMS, QA…"><select id="category" aria-label="Tipo de recurso"><option value="">Todos los recursos</option>OPTIONS</select></div><p id="count" aria-live="polite"></p><div class="grid">CARDS</div><p class="note">Los módulos marcados como receta incluyen contratos y criterios de implementación. Los cuatro starters contienen código ejecutable. Este catálogo no inicia servicios ni publica contenido. Los documentos Markdown se abren como archivos locales.</p></main><script>
const search=document.querySelector('#search'),category=document.querySelector('#category'),items=[...document.querySelectorAll('.item')];function filter(){let count=0;const q=search.value.trim().toLowerCase();for(const el of items){el.hidden=!(el.textContent.toLowerCase().includes(q)&&(!category.value||el.dataset.category===category.value));if(!el.hidden)count++}document.querySelector('#count').textContent=count+' recursos disponibles'}search.addEventListener('input',filter);category.addEventListener('change',filter);filter();</script></body></html>'''.replace('OPTIONS', options).replace('CARDS', cards)
    (ROOT / 'index.html').write_text(text, encoding='utf-8')
    print(json.dumps({'resources': len(items), 'output': 'index.html'}))


if __name__ == '__main__':
    main()
