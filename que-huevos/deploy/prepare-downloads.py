#!/usr/bin/env python3
"""Server overlay: list deployed, authenticated packages without bundling nested ZIPs."""
from pathlib import Path
import html
import sys
root=Path(sys.argv[1]).resolve()
directory=root/'app/public/entrega'
files=sorted((directory/'paquetes').glob('*.zip'))
assert len(files)==2, 'Expected the two reviewed delivery ZIPs'
body=''.join('<li><a href="paquetes/'+html.escape(p.name)+'">'+html.escape(p.name)+'</a> · <a href="paquetes/'+html.escape(p.name)+'.sha256">SHA-256</a></li>' for p in files)
page='<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><link rel="stylesheet" href="/entrega/assets/docs.css"><title>Paquetes de entrega · Qué Huevos</title></head><body><header><a href="/entrega/">Centro privado de entrega</a></header><main><h1>Todo el trabajo.<br>Listo para transferir.</h1><p>Paquetes sin bases de ejecución ni credenciales. El piloto permanece en demostración.</p><ul>'+body+'</ul><p>Los ZIP conservan el estado de su fecha de generación. Consulta el informe de despliegue para conocer la publicación y sus verificaciones.</p></main></body></html>'
(directory/'descargas.html').write_text(page)
p=directory/'index.html';s=p.read_text();s=s.replace('<h2>Fuentes editables y contenido</h2>','<h2>Descargas completas</h2><p><a class="button" href="/entrega/descargas.html">Descargar los dos ZIP</a></p><h2>Fuentes editables y contenido</h2>');p.write_text(s)
print('Two authenticated delivery downloads prepared')
