#!/usr/bin/env python3
"""Build the public executive report; no internal records or credentials."""
from pathlib import Path
from build_delivery import CSS, markdown
R=Path(__file__).resolve().parents[1]
out=R/'app/public/informe';out.mkdir(parents=True,exist_ok=True)
(out/'report.css').write_text(CSS)
body=markdown((R/'docs/09-informe-ejecutivo.md').read_text())
page='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="description" content="Informe del piloto Qué Huevos: restaurante, licencias, entregables, verificación y próximos pasos."><title>Qué Huevos · Informe del proyecto</title><link rel="icon" href="/assets/egg.svg"><link rel="stylesheet" href="/informe/report.css"></head><body><header><a href="/">QUÉ HUEVOS / SOFTVIBES</a><span>INFORME DEL PROYECTO</span><a href="/admin/">Acceso del equipo →</a></header><main><span class="kicker">RESTAURANTE + EXPANSIÓN POR LICENCIAS</span>'''+body+'''<div class="banner">Esta web es una demostración. No procesa pedidos reales, cobros ni envíos a la marca. Usa datos ficticios en las pruebas.</div><p><a class="button" href="/menu/">Explorar menú</a> <a class="button" href="/licencias/">Ver licencias</a> <a class="button" href="/entrega/">Centro privado de entrega</a></p></main><footer>Softvibes · Informe de alcance y resultados verificables · Sin promesas de rendimiento comercial.</footer></body></html>'''
(out/'index.html').write_text(page)
print('Public executive report generated: /informe/')
