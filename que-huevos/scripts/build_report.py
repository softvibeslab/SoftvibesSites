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

# Public, source-linked research summary; operational evidence stays private.
research_out = out / 'huella-digital'
research_out.mkdir(exist_ok=True)
research_body = markdown((R/'docs/12-huella-digital.md').read_text())
research_page = '''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Qué Huevos · Investigación de huella digital</title><link rel="icon" href="/assets/egg.svg"><link rel="stylesheet" href="/informe/report.css"></head><body><header><a href="/">QUÉ HUEVOS / SOFTVIBES</a><a href="/informe/">Informe del proyecto →</a></header><main><span class="kicker">INVESTIGACIÓN CON FUENTES · APLICADA AL SITIO</span><div class="cards"><div class="card"><h3>22 fichas</h3><p>18 URLs distintas; las fichas duplicadas no suman voces independientes.</p></div><div class="card"><h3>9 vistas del lugar</h3><p>Ocho imágenes añadidas. Sede, origen y archivo histórico identificados.</p></div><div class="card"><h3>2 recorridos</h3><p>Visita al restaurante y expansión por licencias.</p></div></div>'''+research_body+'''<p><a class="button" href="/experiencia/">Explorar los espacios</a> <a class="button" href="/entrega/">Expediente privado</a></p></main><footer>Softvibes · Evidencia pública con fecha y límites · 14-dic-2026</footer></body></html>'''
(research_out/'index.html').write_text(research_page)
print('Public research report generated: /informe/huella-digital/')
