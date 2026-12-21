#!/usr/bin/env python3
"""Portable white-label toolkit. Python standard library only."""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unicodedata
from urllib.parse import urlparse
import zipfile
from datetime import date
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[1]
CONTENT_FIELDS = ['id', 'pillar', 'audience', 'topic', 'format', 'channel', 'cta', 'status', 'source_ids', 'asset', 'owner', 'publish_date', 'metric']
STATES = {'observed', 'declared', 'inference', 'proposal', 'demo', 'pending'}
ROOT_DIRS = {'scripts', 'tests', 'docs', 'knowledge', 'registry', 'schemas', 'skills', 'workflows', 'templates', 'starters', 'modules', 'adapters', 'examples', '.github'}
ROOT_FILES = {'README.md', 'AGENTS.md', 'SOUL.md', 'CLAUDE.md', 'VERSION', 'LICENSE', 'THIRD_PARTY_NOTICES.md', 'CHANGELOG.md', '.gitignore', 'distribution.yaml', 'framework.config.example.json', 'index.html'}
EXCLUDED = {'.git', 'node_modules', 'dist', 'build', '.astro', '.venv', '__pycache__', '.pytest_cache', '.cache', '.DS_Store', 'runtime', 'storage', 'private', 'release', 'projects', 'coverage', 'test-results', 'playwright-report'}
SEED_STORAGE = 'starters/astro-php/public/admin/storage'
SEED_FILES = {'.htaccess', 'copies.example.json', 'content.example.json', 'media.example.json', 'settings.example.json', 'trash.example.json', 'login-attempts.example.json'}
EXTENSIONS = {'.md', '.json', '.yaml', '.yml', '.py', '.mjs', '.js', '.ts', '.tsx', '.astro', '.css', '.html', '.php', '.svg', '.txt', '.xml', '.csv', '.sql', '.sh', '.toml', '.lock', '.ini', '.conf'}
MAX_FILE = 12 * 1024 * 1024
MAX_PACKAGE = 150 * 1024 * 1024


class FrameworkError(ValueError):
    pass


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise FrameworkError(f'JSON inválido: {path}: {exc}') from exc


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def atomic_text(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise FrameworkError(f'No se escribe sobre un enlace simbólico: {path}')
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as tmp:
        tmp.write(value)
        temp = Path(tmp.name)
    os.replace(temp, path)


def distribution_files(root=ROOT):
    """Allowlisted roots/extensions, no runtime data or links at any depth."""
    root = Path(root).resolve()
    result = []
    for top in sorted(root.iterdir()):
        if top.name not in ROOT_DIRS | ROOT_FILES:
            continue
        if top.is_symlink():
            raise FrameworkError(f'Enlace simbólico no distribuible: {top.name}')
        if not top.is_dir() and not stat.S_ISREG(top.stat().st_mode):
            raise FrameworkError(f'Archivo especial no distribuible: {top.name}')
        if top.is_file():
            result.append(top)
            continue
        for directory, dirs, files in os.walk(top, followlinks=False):
            parent = Path(directory)
            for name in dirs + files:
                if (parent / name).is_symlink():
                    raise FrameworkError(f'Enlace simbólico no distribuible: {(parent / name).relative_to(root)}')
            relative_parent = parent.relative_to(root).as_posix()
            dirs[:] = sorted(d for d in dirs if d not in EXCLUDED or f'{relative_parent}/{d}' == SEED_STORAGE)
            if relative_parent == SEED_STORAGE:
                dirs[:] = []
            for name in sorted(files):
                path = parent / name
                if relative_parent == SEED_STORAGE and name not in SEED_FILES:
                    continue
                if not stat.S_ISREG(path.stat().st_mode):
                    raise FrameworkError(f'Archivo especial no distribuible: {path.relative_to(root)}')
                if name in EXCLUDED or name == 'config.local.php' or name.endswith(('.pyc', '.log', '.zip', '.db', '.sqlite', '.sqlite3', '.pem', '.key', '.p12', '.json.tmp')):
                    continue
                if name.startswith('.env') and name != '.env.example':
                    continue
                if path.suffix.lower() in EXTENSIONS or name in {'LICENSE', 'NOTICE', '.htaccess', '.gitignore', '.env.example', 'VERSION'}:
                    if path.stat().st_size > MAX_FILE:
                        raise FrameworkError(f'Archivo demasiado grande: {path.relative_to(root)}')
                    result.append(path)
    return sorted(result, key=lambda p: p.relative_to(root).as_posix())


def schema_check(value, schema, location='$'):
    """Validate the JSON Schema keywords used by this distribution, without dependencies."""
    errors = []
    kinds = {'object': dict, 'array': list, 'string': str, 'boolean': bool, 'integer': int, 'number': (int, float), 'null': type(None)}
    accepted = schema.get('type')
    if accepted:
        accepted = accepted if isinstance(accepted, list) else [accepted]
        valid = any(isinstance(value, kinds[k]) and not (k in ('integer', 'number') and isinstance(value, bool)) for k in accepted)
        if not valid:
            return [f'{location}: tipo inválido; esperado {accepted}']
    if 'const' in schema and value != schema['const']:
        errors.append(f'{location}: valor esperado {schema["const"]}')
    if 'enum' in schema and value not in schema['enum']:
        errors.append(f'{location}: valor fuera del catálogo')
    if isinstance(value, dict):
        for key in schema.get('required', []):
            if key not in value:
                errors.append(f'{location}.{key}: requerido')
        props = schema.get('properties', {})
        for key, child in value.items():
            if key in props:
                errors.extend(schema_check(child, props[key], f'{location}.{key}'))
            elif schema.get('additionalProperties') is False:
                errors.append(f'{location}.{key}: campo no permitido')
    if isinstance(value, list):
        if len(value) < schema.get('minItems', 0) or len(value) > schema.get('maxItems', 10000):
            errors.append(f'{location}: cantidad de elementos inválida')
        for i, child in enumerate(value):
            errors.extend(schema_check(child, schema.get('items', {}), f'{location}[{i}]'))
    if isinstance(value, str):
        if len(value) < schema.get('minLength', 0) or len(value) > schema.get('maxLength', 100000):
            errors.append(f'{location}: longitud inválida')
        if 'pattern' in schema and not re.search(schema['pattern'], value):
            errors.append(f'{location}: formato inválido')
        if '\x00' in value:
            errors.append(f'{location}: carácter nulo')
        if schema.get('format') == 'date':
            try:
                date.fromisoformat(value)
                if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
                    raise ValueError()
            except ValueError:
                errors.append(f'{location}: fecha ISO inválida')
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        import math
        if not math.isfinite(value) or value < schema.get('minimum', -float('inf')) or value > schema.get('maximum', float('inf')):
            errors.append(f'{location}: número fuera de rango')
    return errors


def check_project(project, sources=None):
    errors = schema_check(project, read_json(ROOT / 'schemas/project.schema.json'))
    if errors:
        return errors
    try:
        domain = urlparse(project['domain'])
        domain.port
    except ValueError:
        return ['domain: URL inválida']
    if domain.scheme not in {'http', 'https'} or not domain.hostname or domain.username or domain.password or domain.query or domain.fragment:
        errors.append('domain: se requiere una URL http/https sin credenciales, query ni fragmento')
    if project['contact']['email'] and not re.fullmatch(r'[^\s<>@]+@[^\s<>@]+\.[^\s<>@]+', project['contact']['email']):
        errors.append('contact.email: formato inválido')
    try:
        ZoneInfo(project['timezone'])
    except (ValueError, ZoneInfoNotFoundError):
        errors.append('timezone: zona IANA desconocida (instalar tzdata del sistema si falta)')
    ids = [x['id'] for x in project['offers']]
    if len(set(ids)) != len(ids):
        errors.append('offers: IDs duplicados')
    ids = [x['id'] for x in project['findings']]
    if len(set(ids)) != len(ids):
        errors.append('findings: IDs duplicados')
    if not project['demo'] and domain.hostname and (domain.hostname.endswith('.example') or domain.hostname in {'example.com', 'example.org', 'example.net', 'localhost'}):
        errors.append('domain: un proyecto no demo necesita dominio real confirmado')
    if sources is not None:
        errors.extend(schema_check(sources, read_json(ROOT / 'schemas/sources.schema.json')))
        if errors:
            return errors
        source_ids = [x['id'] for x in sources['sources']]
        if len(source_ids) != len(set(source_ids)):
            errors.append('sources: IDs duplicados')
        for s in sources['sources']:
            try:
                u = urlparse(s['url'])
                u.port
            except ValueError:
                errors.append(f'sources.{s["id"]}: URL inválida')
                continue
            if u.scheme not in {'http', 'https'} or not u.hostname or u.username or u.password:
                errors.append(f'sources.{s["id"]}: URL http/https inválida')
        for finding in project['findings']:
            if any(s not in source_ids for s in finding['source_ids']):
                errors.append(f'findings.{finding["id"]}: referencia de fuente inexistente')
            if finding['status'] in {'observed', 'declared'} and not finding['source_ids']:
                errors.append(f'findings.{finding["id"]}: falta evidencia')
    return errors


def read_content(path, source_ids):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != CONTENT_FIELDS:
            raise FrameworkError('content.csv: encabezado inválido; consultar templates/content-matrix.csv')
        rows = list(reader)
    seen = set()
    schema = read_json(ROOT / 'schemas/content.schema.json')
    for n, row in enumerate(rows, 2):
        if None in row or any(v is None for v in row.values()):
            raise FrameworkError(f'content.csv:{n}: número de columnas inválido')
        errors = schema_check(row, schema)
        if errors:
            raise FrameworkError(f'content.csv:{n}: ' + '; '.join(errors))
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}', row['id']) or row['id'] in seen:
            raise FrameworkError(f'content.csv:{n}: ID inválido o duplicado')
        seen.add(row['id'])
        if row['status'] not in {'idea', 'draft', 'review', 'approved', 'published', 'archived'}:
            raise FrameworkError(f'content.csv:{n}: estado inválido')
        for source_id in filter(None, row['source_ids'].split(';')):
            if source_id not in source_ids:
                raise FrameworkError(f'content.csv:{n}: fuente inexistente {source_id}')
        if row['publish_date']:
            try:
                date.fromisoformat(row['publish_date'])
            except ValueError as exc:
                raise FrameworkError(f'content.csv:{n}: fecha inválida') from exc
    return rows


ONBOARDING_PHASES = [
    ('F0', 'Primer contacto y encuadre'),
    ('F1', 'Diagnóstico de presencia'),
    ('F2', 'Marca y activos'),
    ('F3', 'Sedes y operación'),
    ('F4', 'Menú: importación'),
    ('F5', 'Configuración y construcción'),
    ('F6', 'Preview y QA'),
    ('F7', 'Aprobación y entrega'),
    ('F8', 'Post-lanzamiento'),
]
ONBOARDING_GATES = {
    'G1': ('roger', 'Alcance, preset y contacto'),
    'G2': ('cliente', 'Hechos de sedes'),
    'G3': ('cliente+roger', 'Menú y precios'),
    'G4': ('roger', 'QA firmado'),
    'G5': ('cliente', 'Aceptación de la entrega'),
    'G6': ('roger+cliente', 'Publicar, dominio, pagos y mensajes'),
}


def default_onboarding(slug):
    return {
        'schema_version': 'onboarding-1',
        'client_slug': slug,
        'phase': 'F0',
        'phases': [
            {'id': phase_id, 'name': name, 'status': 'in_progress' if phase_id == 'F0' else 'pending'}
            for phase_id, name in ONBOARDING_PHASES
        ],
        'gates': {
            gate: {'status': 'pending', 'approver': approver, 'label': label}
            for gate, (approver, label) in ONBOARDING_GATES.items()
        },
        'open_questions': [],
        'authorizations': [],
        'artifacts': ['brand.json', 'intake/'],
    }


def check_onboarding(data):
    errors = schema_check(data, read_json(ROOT / 'schemas/onboarding.schema.json'))
    if errors:
        return errors
    ids = [item['id'] for item in data['phases']]
    expected = [phase_id for phase_id, _name in ONBOARDING_PHASES]
    if ids != expected:
        errors.append('onboarding.phases: se requieren F0 a F8, en ese orden y sin repetir')
    return errors


def check_brand_file(data):
    if not isinstance(data, dict) or not str(data.get('name', '')).strip():
        return ['brand.json: falta name']
    colors = data.get('colors') or {}
    if not isinstance(colors, dict):
        return ['brand.json: colors debe ser un objeto']
    errors = []
    for key, value in colors.items():
        if not isinstance(value, str) or not re.fullmatch(r'#[0-9a-fA-F]{6}', value):
            errors.append(f'brand.json: color {key} inválido')
    return errors


def load_project(directory):
    directory = Path(directory).resolve()
    project = read_json(directory / 'project.json')
    sources = read_json(directory / 'sources.json')
    errors = check_project(project, sources)
    if errors:
        raise FrameworkError('\n'.join(errors))
    rows = read_content(directory / 'content.csv', {s['id'] for s in sources['sources']})
    if (directory / 'brand.json').is_file():
        errors = check_brand_file(read_json(directory / 'brand.json'))
        if errors:
            raise FrameworkError('\n'.join(errors))
    if (directory / 'onboarding.json').is_file():
        errors = check_onboarding(read_json(directory / 'onboarding.json'))
        if errors:
            raise FrameworkError('\n'.join(errors))
    return project, sources, rows


def esc(value):
    return html.escape(str(value), quote=True)


def page(project, title, body, *, analysis=False):
    robots = '<meta name="robots" content="noindex,nofollow">' if project['demo'] or analysis else ''
    prefix = '../' if analysis else ''
    demo = '<div class="demo">Demostración ficticia · contenido de ejemplo</div>' if project['demo'] else ''
    return f'''<!doctype html>
<html lang="{esc(project['locale'])}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · {esc(project['brand']['name'])}</title><meta name="description" content="{esc(project['brand']['description'])}">{robots}
<link rel="stylesheet" href="{prefix}assets/site.css"><style>:root{{--accent:{project['brand']['accent']}}}</style></head>
<body>{demo}<a class="skip" href="#main">Saltar al contenido</a><header><a class="wordmark" href="{prefix}index.html">{esc(project['brand']['name'])}</a><nav aria-label="Principal"><a href="{prefix}index.html#oferta">Oferta</a><a href="{prefix}index.html#contacto">Contacto</a></nav></header>
<main id="main">{body}</main><footer><p>{esc(project['brand']['name'])} · {esc(project['locale'])}</p><p>Las consultas se revisan antes de confirmar alcance y disponibilidad.</p></footer><script src="{prefix}assets/site.js" defer></script></body></html>'''


def render_project(directory):
    directory = Path(directory).resolve()
    project, sources, rows = load_project(directory)
    if project['starter'] != 'static':
        raise FrameworkError('render genera solo el starter static. Para CMS, usar su ciclo editorial y README.')
    site = directory / 'site'
    if site.is_symlink() or any(p.is_symlink() for p in site.rglob('*')):
        raise FrameworkError('No se renderiza dentro de enlaces simbólicos')
    (site / 'assets').mkdir(parents=True, exist_ok=True)
    for filename in ('site.css', 'site.js'):
        shutil.copyfile(ROOT / 'starters/static/assets' / filename, site / 'assets' / filename)
    offers = ''
    for i, offer in enumerate(project['offers'], 1):
        price = 'Alcance y precio por confirmar' if offer['price'] is None else f'{offer["price"]:,.2f} {project["currency"]}'
        offers += f'<article class="card"><span class="number">{i:02}</span><h3>{esc(offer["title"])}</h3><p>{esc(offer["description"])}</p><p class="price">{esc(price)}</p><a href="#contacto" data-offer="{esc(offer["title"])}">Preparar consulta <span aria-hidden="true">↗</span></a></article>'
    questions = ''.join(f'<details><summary>{esc(q["question"])}</summary><p>{esc(q["answer"])}</p></details>' for q in project['faq'])
    options = ''.join(f'<option value="{esc(o["title"])}">{esc(o["title"])}</option>' for o in project['offers'])
    body = f'''<section class="hero"><div><p class="eyebrow">{esc(project['niche'].replace('-', ' '))}</p><h1>{esc(project['brand']['tagline'])}</h1><p class="lede">{esc(project['brand']['description'])}</p><a class="button" href="#oferta">Explorar la oferta <span aria-hidden="true">↗</span></a></div><div class="hero-art" aria-hidden="true"><div class="orbit"></div><span>01 / Descubrir<br>02 / Dar forma<br>03 / Avanzar</span></div></section>
<section id="oferta"><div class="section-title"><p class="eyebrow">Una decisión a la vez</p><h2>Encuentra tu punto de partida.</h2></div><div class="cards">{offers}</div></section>
<section class="split"><div><p class="eyebrow">Cómo trabajamos</p><h2>Claridad desde la primera conversación.</h2></div><ol class="steps"><li><strong>Comparte tu objetivo.</strong><p>Define qué necesitas y qué información falta.</p></li><li><strong>Revisa una propuesta.</strong><p>Confirma alcance, tiempos y condiciones antes de avanzar.</p></li><li><strong>Decide el siguiente paso.</strong><p>La consulta inicial no confirma una contratación.</p></li></ol></section>
<section class="split"><div><p class="eyebrow">Antes de comenzar</p><h2>Preguntas frecuentes.</h2></div><div>{questions}</div></section>
<section id="contacto" class="contact"><div><p class="eyebrow">Conversemos</p><h2>{esc(project['conversion']['label'])}</h2><p>Prepara un resumen y revisa el mensaje antes de compartirlo. Este formulario no almacena ni envía tus datos.</p></div><form id="consultation" data-brand="{esc(project['brand']['name'])}" data-whatsapp="{esc(project['contact']['whatsapp'])}"><label for="offer">Me interesa</label><select id="offer">{options}</select><label for="goal">Mi objetivo</label><textarea id="goal" maxlength="600" rows="3" placeholder="Describe brevemente lo que buscas"></textarea><button class="button" type="submit">Preparar mensaje</button><output id="summary" aria-live="polite"></output><div id="actions" hidden><button type="button" id="copy">Copiar mensaje</button><a id="whatsapp" hidden target="_blank" rel="noopener noreferrer">Abrir WhatsApp</a></div><p id="contact-status" class="muted">{'Canal comercial configurado; el envío ocurre en WhatsApp.' if project['contact']['whatsapp'] else 'Canal comercial pendiente. Puedes copiar el resumen.'}</p></form></section>'''
    atomic_text(site / 'index.html', page(project, 'Inicio', body))
    findings = ''.join(f'<article class="card"><span class="eyebrow">{esc(f["status"])}</span><h2>{esc(f["title"])}</h2><p>{esc(f["detail"])}</p><p>Fuentes: {esc(", ".join(f["source_ids"]) or "Pendientes")}</p></article>' for f in project['findings'])
    source_list = ''.join(f'<li><a href="{esc(s["url"])}" rel="noopener noreferrer">{esc(s["title"])}</a> · {esc(s["consulted_at"])} · {esc(s["status"])}</li>' for s in sources['sources'])
    analysis = f'<section><p class="eyebrow">Diagnóstico de trabajo</p><h1>Hallazgos y próximos pasos.</h1><p>Las propuestas e inferencias requieren validación. Esta página no contiene datos privados; noindex no restringe el acceso.</p><div class="cards">{findings}</div><h2>Registro de fuentes</h2><ul>{source_list}</ul></section>'
    atomic_text(site / 'analisis/index.html', page(project, 'Análisis', analysis, analysis=True))
    atomic_text(site / 'robots.txt', 'User-agent: *\nDisallow: /\n' if project['demo'] else 'User-agent: *\nDisallow: /analisis/\n')
    return site


def materialize_restaurant(staging, project):
    """Escribe marca, expediente e intake en la raíz. No copia datos de otro cliente."""
    brand = {
        'schema_version': 'brand-1',
        'name': project['brand']['name'],
        'wordmark': project['brand']['name'].upper(),
        'slug': project['project_id'],
        'tagline': project['brand']['tagline'],
        'tagline_en': '',
        'description': project['brand']['description'],
        'kicker': project['niche'].replace('-', ' ').upper(),
        'region': '',
        'logo': '',
        'theme_color': project['brand']['accent'],
        'colors': {
            'cream': '#f7f3e8', 'ink': '#242720', 'sun': project['brand']['accent'],
            'orange': project['brand']['accent'], 'green': '#dce4c8',
        },
        'contact': {
            'email': project['contact'].get('email', ''),
            'whatsapp': project['contact'].get('whatsapp', ''),
            'website': project['domain'],
            'order_greeting': 'Hola {name}, mi pedido es {number}.',
        },
        'social': [], 'channels': [], 'order_links': {},
        'ticker': [project['brand']['name']],
        'footer_places': '',
        'footer_line': 'Ejemplo local. Nada se publica solo.' if project['demo'] else '',
        'database_file': project['project_id'] + '.sqlite3',
        'orders_export': project['project_id'] + '-orders.csv',
        'demo_email_domain': 'demo.' + project['project_id'] + '.local',
        'credentials_heading': project['brand']['name'].upper() + ' · SOLO DEMOSTRACIÓN',
        'currency': project['currency'],
        'locale': project['locale'],
        'timezone': project['timezone'],
    }
    write_json(staging / 'brand.json', brand)
    write_json(staging / 'onboarding.json', default_onboarding(project['project_id']))
    intake_dest = staging / 'intake'
    if intake_dest.exists():
        shutil.rmtree(intake_dest)
    shutil.copytree(ROOT / 'starters' / 'gastronomy' / 'intake', intake_dest)
    demo = '<p>Demostración ficticia · precios sin verificar</p>' if project['demo'] else ''
    atomic_text(staging / 'site' / 'index.html', f'''<!doctype html>
<html lang="{esc(project['locale'])}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>{esc(project['brand']['name'])}</title>
<style>body{{font:18px system-ui;margin:0;background:#f7f3e8;color:#242720}}main{{max-width:720px;margin:48px auto;padding:0 20px}}h1{{font-size:48px;line-height:1.05}}</style></head>
<body>{demo}<main><p>Restaurante</p><h1>{esc(project['brand']['name'])}</h1><p>{esc(project['brand']['tagline'])}</p>
<p>{esc(project['brand']['description'])}</p><p>El menú entra por <code>intake/</code>. La vista previa no publica ni marca precios como verificados.</p></main></body></html>''')


def init_project(config, output, starter=None):
    config = Path(config).resolve()
    project = read_json(config)
    if starter:
        project['starter'] = starter
    errors = check_project(project)
    if errors:
        raise FrameworkError('\n'.join(errors))
    target = Path(output).expanduser().absolute()
    if target.exists() or target.is_symlink():
        raise FrameworkError('El destino ya existe; no se sobrescribe')
    if any(p.is_symlink() for p in [target.parent, *target.parents]):
        # /tmp is a system symlink on macOS; normalize the parent, while refusing target links.
        target = target.parent.resolve() / target.name
    if target == ROOT or target in ROOT.parents or any(target.is_relative_to(ROOT / p) for p in ROOT_DIRS):
        raise FrameworkError('Usar un directorio nuevo fuera de las fuentes del framework (por ejemplo projects/demo)')
    starter_dir = ROOT / 'starters' / project['starter']
    if not starter_dir.is_dir():
        raise FrameworkError('Starter no disponible')
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix='.sites-init-', dir=target.parent))
    try:
        write_json(staging / 'project.json', project)
        sources_path = config.parent / 'sources.json'
        sources = read_json(sources_path) if sources_path.exists() else {'schema_version': '1.0', 'sources': []}
        write_json(staging / 'sources.json', sources)
        content_path = config.parent / 'content.csv'
        if content_path.exists():
            shutil.copyfile(content_path, staging / 'content.csv')
        else:
            with (staging / 'content.csv').open('w', encoding='utf-8', newline='') as f:
                csv.writer(f).writerow(CONTENT_FIELDS)
        load_project(staging)
        (staging / 'site').mkdir()
        if project['starter'] == 'static':
            render_project(staging)
        else:
            for path in distribution_files():
                if path.is_relative_to(starter_dir):
                    destination = staging / 'site' / path.relative_to(starter_dir)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(path, destination)
            configure = staging / 'site/scripts/configure.mjs'
            if project['starter'] == 'astro-php' and configure.exists():
                if not shutil.which('node'):
                    raise FrameworkError('Node requerido para configurar Astro; consultar doctor')
                subprocess.run(['node', str(configure), '--config', str(staging / 'project.json')], cwd=staging / 'site', check=True, capture_output=True, text=True)
        if project['starter'] == 'gastronomy':
            materialize_restaurant(staging, project)
            load_project(staging)
        (staging / 'docs').mkdir()
        write_json(staging / 'docs/selection.json', {'starter': project['starter'], 'niche': project['niche'], 'origin': 'neutral-framework', 'demo': project['demo'], 'external_actions_authorized': False})
        extra = ''
        if project['starter'] == 'gastronomy':
            extra = '- Restaurante: edita brand.json, onboarding.json e intake/. site/README.md explica el motor.\n- El dry-run del menú no escribe. Publicar o importar exige autorización.\n'
        (staging / 'README.md').write_text('# ' + project['brand']['name'] + '\n\nProyecto generado desde Sites Framework.\n\n- Edita project.json, sources.json y content.csv.\n' + extra + '- Valida desde el framework con `python3 scripts/framework.py validate RUTA_PROYECTO`.\n- Static: `python3 -m http.server 8080 --directory site`. Los CMS tienen README dentro de site/.\n- El diagnóstico no debe contener datos privados. Las acciones externas necesitan autorización explícita.\n', encoding='utf-8')
        staging.rename(target)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return target


def spreadsheet_safe(value):
    value = str(value)
    return "'" + value if value.lstrip().startswith(('=', '+', '-', '@')) or value.startswith(('\t', '\r', '\n')) else value


def xlsx_bytes(rows):
    def col(n):
        s = ''
        while n:
            n, r = divmod(n - 1, 26)
            s = chr(65 + r) + s
        return s
    table = [CONTENT_FIELDS] + [[row[k] for k in CONTENT_FIELDS] for row in rows]
    cells = []
    for ri, row in enumerate(table, 1):
        parts = []
        for ci, value in enumerate(row, 1):
            clean = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(value))
            parts.append(f'<c r="{col(ci)}{ri}" t="inlineStr"><is><t xml:space="preserve">{xml_escape(clean)}</t></is></c>')
        cells.append(f'<row r="{ri}">{"".join(parts)}</row>')
    files = {
        '[Content_Types].xml': '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>',
        '_rels/.rels': '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        'xl/workbook.xml': '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Contenido" sheetId="1" r:id="rId1"/></sheets></workbook>',
        'xl/_rels/workbook.xml.rels': '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>',
        'xl/worksheets/sheet1.xml': '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" state="frozen"/></sheetView></sheetViews><sheetData>' + ''.join(cells) + f'</sheetData><autoFilter ref="A1:M{len(table)}"/></worksheet>'
    }
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, value in files.items():
            z.writestr(name, value.encode('utf-8'))
    return buffer.getvalue()


def export_matrix(directory, fmt):
    directory = Path(directory).resolve()
    project, _, rows = load_project(directory)
    out = directory / 'exports'
    if out.is_symlink():
        raise FrameworkError('exports no puede ser enlace simbólico')
    out.mkdir(exist_ok=True)
    target = out / f'content.{fmt}'
    if target.is_symlink():
        raise FrameworkError('Destino enlazado no permitido')
    if fmt == 'csv':
        with target.open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(CONTENT_FIELDS)
            writer.writerows([[spreadsheet_safe(r[k]) for k in CONTENT_FIELDS] for r in rows])
    elif fmt == 'xlsx':
        target.write_bytes(xlsx_bytes(rows))
    else:
        heads = ''.join(f'<th scope="col">{esc(k)}</th>' for k in CONTENT_FIELDS)
        body = ''.join('<tr>' + ''.join(f'<td>{esc(row[k])}</td>' for k in CONTENT_FIELDS) + '</tr>' for row in rows)
        target.write_text(f'<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Matriz · {esc(project["brand"]["name"])}</title><style>body{{font:15px system-ui;margin:2rem;background:#fafaf7;color:#202523}}div{{overflow:auto}}table{{border-collapse:collapse}}th,td{{padding:12px;border:1px solid #ccc;text-align:left;vertical-align:top}}th{{background:#e6eee8}}</style><h1>Matriz de contenido · {esc(project["brand"]["name"])}</h1><p>Borrador de trabajo. Publicar en esta tabla no envía contenido a ninguna plataforma.</p><div><table><thead><tr>{heads}</tr></thead><tbody>{body}</tbody></table></div></html>', encoding='utf-8')
    return target


def audit(path, *, distribution=False):
    path = Path(path).resolve()
    issues = []
    if distribution:
        files = distribution_files(path)
    else:
        files = []
        for directory, dirs, names in os.walk(path):
            parent = Path(directory)
            for name in dirs + names:
                if (parent / name).is_symlink():
                    issues.append(f'enlace simbólico: {(parent / name).relative_to(path)}')
            dirs[:] = [d for d in dirs if d not in EXCLUDED and not (parent / d).is_symlink()]
            for name in names:
                p = parent / name
                if p.is_symlink():
                    continue
                if name.startswith('.env') and name != '.env.example' or name == 'config.local.php' or p.suffix in {'.pem', '.key', '.db', '.sqlite', '.sqlite3'}:
                    issues.append(f'archivo privado no exportable: {p.relative_to(path)}')
                elif p.suffix in EXTENSIONS or name in ROOT_FILES:
                    files.append(p)
    patterns = [
        (re.compile(r'/Users/[A-Za-z0-9_.-]+/'), 'ruta personal absoluta'),
        (re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'), 'clave privada'),
        (re.compile(r'\b(?:ghp_|github_pat_|sk_live_|sk-proj-)[A-Za-z0-9_\-]{20,}'), 'token de proveedor'),
        (re.compile(r'\beyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{15,}\b'), 'token JWT'),
    ]
    deny = read_json(ROOT / 'registry/export-policy.json').get('forbidden_literals', [])
    for f in files:
        if f.stat().st_size > MAX_FILE:
            issues.append(f'archivo excesivo: {f.relative_to(path)}')
            continue
        try:
            content = f.read_text(encoding='utf-8')
        except UnicodeError:
            continue
        relative = f.relative_to(path).as_posix()
        for pattern, label in patterns:
            if pattern.search(content):
                issues.append(f'{relative}: {label} (valor omitido)')
        if relative != 'registry/export-policy.json':
            for literal in deny:
                if literal.lower() in content.lower():
                    issues.append(f'{relative}: referencia de origen no permitida (valor omitido)')
    return {'ok': not issues, 'files_checked': len(files), 'issues': issues, 'scope': 'allowlisted-distribution' if distribution else 'project', 'limitation': 'Auditoría heurística; complementar con revisión de derechos, medios y datos. No es un escáner universal de secretos.'}


def verify_package(filename):
    try:
        with zipfile.ZipFile(filename) as z:
            infos = z.infolist()
            names = [i.filename for i in infos]
            canonical_names = [unicodedata.normalize('NFC', n).casefold() for n in names]
            if not names or len(names) != len(set(canonical_names)) or len(names) > 10000:
                raise FrameworkError('ZIP vacío, duplicado o excesivo')
            total = 0
            roots = set()
            for i in infos:
                p = PurePosixPath(i.filename)
                if p.is_absolute() or '..' in p.parts or '\\' in i.filename or not p.parts or ':' in p.parts[0] or i.filename != p.as_posix() or (i.external_attr >> 16) & 0o170000 == 0o120000:
                    raise FrameworkError('Ruta insegura en ZIP')
                total += i.file_size
                if i.file_size > MAX_FILE or total > MAX_PACKAGE:
                    raise FrameworkError('ZIP excede límites de tamaño')
                roots.add(p.parts[0])
            if len(roots) != 1:
                raise FrameworkError('ZIP necesita una única raíz')
            prefix = next(iter(roots)) + '/'
            manifest = json.loads(z.read(prefix + 'manifest.json'))
            entries = manifest['files']
            if not isinstance(entries, list):
                raise FrameworkError('Manifiesto inválido')
            expected = {prefix + e['path'] for e in entries}
            if len(expected) != len(entries) or set(names) != expected | {prefix + 'manifest.json'}:
                raise FrameworkError('Manifiesto y archivos no coinciden')
            for entry in entries:
                payload = z.read(prefix + entry['path'])
                if len(payload) != entry['size'] or hashlib.sha256(payload).hexdigest() != entry['sha256']:
                    raise FrameworkError('Integridad incorrecta: ' + entry['path'])
            return {'ok': True, 'version': manifest['version'], 'files': len(entries), 'bytes': total, 'root': prefix[:-1], 'sha256': hashlib.sha256(Path(filename).read_bytes()).hexdigest()}
    except (zipfile.BadZipFile, KeyError, TypeError, ValueError, OSError) as exc:
        if isinstance(exc, FrameworkError):
            raise
        raise FrameworkError(f'Paquete inválido: {exc}') from exc


def pack(output, root=ROOT):
    root = Path(root).resolve()
    review = audit(root, distribution=True)
    if not review['ok']:
        raise FrameworkError('Auditoría falló:\n' + '\n'.join(review['issues']))
    version = (root / 'VERSION').read_text().strip()
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        raise FrameworkError('VERSION inválida')
    files = distribution_files(root)
    for required in ['README.md', 'AGENTS.md', 'SOUL.md', 'scripts/framework.py', 'skills/operar-framework/SKILL.md']:
        if root / required not in files:
            raise FrameworkError('Falta componente requerido: ' + required)
    blobs = [(p.relative_to(root).as_posix(), p.read_bytes()) for p in files]
    manifest = {'schema_version': '1.0', 'name': 'sites-framework', 'version': version, 'files': [{'path': n, 'size': len(b), 'sha256': hashlib.sha256(b).hexdigest()} for n, b in blobs]}
    blobs.append(('manifest.json', (json.dumps(manifest, ensure_ascii=False, indent=2) + '\n').encode()))
    directory = Path(output).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f'sites-framework-{version}.zip'
    if target.is_symlink():
        raise FrameworkError('Destino ZIP enlazado no permitido')
    with tempfile.NamedTemporaryFile(dir=directory, suffix='.zip', delete=False) as tmp:
        temp = Path(tmp.name)
    try:
        with zipfile.ZipFile(temp, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name, payload in sorted(blobs):
                info = zipfile.ZipInfo(f'sites-framework-{version}/{name}', date_time=(2020, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (0o100755 if name.endswith('.sh') else 0o100644) << 16
                z.writestr(info, payload)
        verification = verify_package(temp)
        os.replace(temp, target)
    finally:
        temp.unlink(missing_ok=True)
    atomic_text(target.with_suffix('.zip.sha256'), verification['sha256'] + '  ' + target.name + '\n')
    return target


def starter_ids():
    return [item['id'] for item in read_json(ROOT / 'registry/catalog.json')['starters']]


def doctor():
    return {'python': sys.version.split()[0], 'core_ready': sys.version_info >= (3, 11), 'optional_tools': {name: bool(shutil.which(name)) for name in ['node', 'npm', 'php', 'git', 'hermes']}, 'note': 'El núcleo requiere Python 3.11+. Cada starter documenta requisitos propios; detectar un ejecutable no confirma una conexión o sesión.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description='Sites Framework: investigar, crear, validar y distribuir sin depender del equipo de origen.')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('doctor')
    sub.add_parser('list')
    p = sub.add_parser('init'); p.add_argument('--config', required=True); p.add_argument('--output', required=True); p.add_argument('--starter', choices=starter_ids())
    for name in ('validate', 'render'):
        p = sub.add_parser(name); p.add_argument('project')
    p = sub.add_parser('matrix'); p.add_argument('project'); p.add_argument('--format', choices=['csv', 'xlsx', 'html'], required=True)
    p = sub.add_parser('audit'); p.add_argument('path'); p.add_argument('--distribution', action='store_true')
    p = sub.add_parser('pack'); p.add_argument('--output', required=True)
    p = sub.add_parser('verify'); p.add_argument('zip')
    args = parser.parse_args(argv)
    try:
        if args.command == 'doctor':
            result = doctor()
        elif args.command == 'list':
            result = read_json(ROOT / 'registry/catalog.json')
        elif args.command == 'init':
            result = {'created': str(init_project(args.config, args.output, args.starter))}
        elif args.command == 'validate':
            p, sources, rows = load_project(args.project)
            result = {'ok': True, 'project': p['project_id'], 'sources': len(sources['sources']), 'content_rows': len(rows), 'external_actions_authorized': False}
        elif args.command == 'render':
            result = {'rendered': str(render_project(args.project))}
        elif args.command == 'matrix':
            result = {'exported': str(export_matrix(args.project, args.format))}
        elif args.command == 'audit':
            result = audit(args.path, distribution=args.distribution)
            print(json.dumps(result, ensure_ascii=False, indent=2)); return 0 if result['ok'] else 1
        elif args.command == 'pack':
            result = {'package': str(pack(args.output))}
        else:
            result = verify_package(args.zip)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (FrameworkError, OSError, subprocess.CalledProcessError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
