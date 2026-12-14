"""Lee el intake CSV de un restaurante, lo valida y arma un paquete.

El modo de vista previa no escribe archivos ni toca una base. Los precios
salen siempre como no verificados: marcarlos vigentes es una aprobación humana.
"""
from __future__ import annotations

import csv
import io
import json
import re
import secrets
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

WEEKDAYS = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']
SLUG = re.compile(r'^[a-z0-9-]{1,60}$')
HEX = re.compile(r'^#[0-9a-fA-F]{6}$')
HOUR = re.compile(r'^(?:[01]\d|2[0-3]):[0-5]\d$')
PHONE = re.compile(r'^\+?\d{10,15}$')
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
SENSITIVE_ACTIONS = ('publish', 'import_production', 'price_change', 'send_message', 'point_domain')

FILES = {
    'negocio': ['nombre', 'slug', 'moneda', 'zona_horaria', 'prioridades', 'cobertura_menu', 'sitio', 'correo', 'whatsapp'],
    'branding': ['nombre', 'eslogan', 'descripcion', 'logo', 'color_crema', 'color_tinta', 'color_sol', 'color_acento', 'color_fondo', 'correo', 'whatsapp', 'sitio'],
    'sedes': ['id', 'nombre', 'ciudad', 'direccion', 'zona_horaria', 'horario', 'whatsapp', 'telefono', 'operador', 'impuesto_bps', 'empaque_mxn', 'capacidad', 'mapas', 'sitio', 'fuente'],
    'categorias': ['id', 'nombre', 'nombre_en'],
    'productos': ['id', 'sku', 'slug', 'sedes', 'categoria', 'nombre', 'nombre_en', 'descripcion', 'descripcion_en', 'precio_mxn', 'empaque_mxn', 'opciones', 'fuente', 'pagina', 'observado'],
}


class IntakeError(ValueError):
    pass


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')


def new_id(prefix):
    return prefix + secrets.token_hex(8)


def _issue(bucket, file, row, field, message):
    bucket.append({'file': file, 'row': row, 'field': field, 'message': message})


def read_table(directory, name):
    path = Path(directory) / f'{name}.csv'
    if not path.is_file():
        raise IntakeError(f'Falta {name}.csv')
    try:
        raw = path.read_text(encoding='utf-8-sig')
    except UnicodeDecodeError as exc:
        raise IntakeError(f'{name}.csv no es UTF-8') from exc
    reader = csv.DictReader(io.StringIO(raw))
    if reader.fieldnames != FILES[name]:
        raise IntakeError(f'{name}.csv: el encabezado no coincide con la plantilla')
    rows = []
    for number, row in enumerate(reader, 2):
        if None in row or any(value is None for value in row.values()):
            raise IntakeError(f'{name}.csv:{number}: número de columnas inválido')
        rows.append((number, {key: (value or '').strip() for key, value in row.items()}))
    return rows


def _valid_date(value):
    if not DATE.fullmatch(value or ''):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def _pesos(value, field, low, high, errors, file, row, empty_zero=False):
    if value == '' and empty_zero:
        return 0
    if not re.fullmatch(r'\d+', value or ''):
        _issue(errors, file, row, field, f'{field} debe ser un entero en pesos MXN, sin decimales')
        return None
    number = int(value)
    if number < low or number > high:
        _issue(errors, file, row, field, f'{field} fuera de rango ({low} a {high} MXN)')
        return None
    return number


def _zone(value, errors, file, row, field):
    try:
        ZoneInfo(value)
    except (ValueError, ZoneInfoNotFoundError):
        _issue(errors, file, row, field, 'Zona horaria IANA inválida')
        return False
    return True


def parse_hours(value, errors, row):
    if not value:
        _issue(errors, 'sedes.csv', row, 'horario', 'Falta el horario')
        return {}
    hours = {}
    for part in value.split('|'):
        day, sep, span = part.partition('=')
        start, dash, end = span.partition('-')
        if not sep or not dash or day not in WEEKDAYS + ['todos'] or not HOUR.fullmatch(start) or not HOUR.fullmatch(end):
            _issue(errors, 'sedes.csv', row, 'horario', 'Usa mon=07:00-15:00 o todos=07:00-15:00, separados por |')
            return {}
        for key in (WEEKDAYS if day == 'todos' else [day]):
            hours.setdefault(key, []).append([start, end])
    for intervals in hours.values():
        if len(intervals) > 4:
            _issue(errors, 'sedes.csv', row, 'horario', 'Máximo 4 intervalos por día')
            return hours
        previous = ''
        for start, end in intervals:
            if start >= end or start < previous:
                _issue(errors, 'sedes.csv', row, 'horario', 'Horarios superpuestos o invertidos')
                return hours
            previous = end
    return hours


def parse_options(value, errors, row):
    if not value:
        return []
    groups = []
    seen = set()
    for raw in [part.strip() for part in value.split(';') if part.strip()]:
        bits = raw.split(':', 3)
        if len(bits) != 4 or not SLUG.fullmatch(bits[0]) or not re.fullmatch(r'\d+', bits[1] or '') or not re.fullmatch(r'\d+', bits[2] or ''):
            _issue(errors, 'productos.csv', row, 'opciones', 'Formato: grupo:min:max:id=nombre=precio|id=nombre=precio')
            continue
        options = []
        for piece in bits[3].split('|'):
            opt_id, sep1, rest = piece.partition('=')
            label, sep2, price = rest.partition('=')
            if not sep1 or not sep2 or not SLUG.fullmatch(opt_id) or not label or not re.fullmatch(r'\d+', price):
                _issue(errors, 'productos.csv', row, 'opciones', f'Opción inválida: {piece}')
                continue
            if opt_id in seen:
                _issue(errors, 'productos.csv', row, 'opciones', 'Los id de opción deben ser únicos en el producto')
            seen.add(opt_id)
            cents = int(price) * 100
            if cents > 100000:
                _issue(errors, 'productos.csv', row, 'opciones', 'El extra supera 1,000 MXN')
            options.append({'id': opt_id, 'name': label, 'price_cents': cents})
        low, high = int(bits[1]), int(bits[2])
        if not options or high < low or high > len(options) or low > len(options):
            _issue(errors, 'productos.csv', row, 'opciones', 'min y max deben caber en las opciones del grupo')
        groups.append({'id': bits[0], 'name': bits[0].replace('-', ' '), 'required': low > 0, 'min': low, 'max': high, 'options': options})
    if len(groups) > 12:
        _issue(errors, 'productos.csv', row, 'opciones', 'Máximo 12 grupos de opciones')
    return groups


def preview(directory):
    """Valida el directorio de intake y devuelve el reporte. No escribe nada."""
    directory = Path(directory)
    errors, warnings = [], []
    tables = {}
    for name in FILES:
        try:
            tables[name] = read_table(directory, name)
        except IntakeError as exc:
            _issue(errors, f'{name}.csv', 1, 'archivo', str(exc))
            tables[name] = []
    if len(tables['negocio']) != 1:
        _issue(errors, 'negocio.csv', 0, 'archivo', 'Se espera exactamente una fila de negocio')
    if len(tables['branding']) != 1:
        _issue(errors, 'branding.csv', 0, 'archivo', 'Se espera exactamente una fila de marca')

    business, branding = {}, {}
    if len(tables['negocio']) == 1:
        row_n, row = tables['negocio'][0]
        business = {
            'name': row['nombre'], 'slug': row['slug'], 'currency': row['moneda'],
            'timezone': row['zona_horaria'], 'priorities': [p for p in row['prioridades'].split('|') if p],
            'menu_scope': row['cobertura_menu'], 'website': row['sitio'],
            'email': row['correo'], 'whatsapp': row['whatsapp'],
        }
        if not row['nombre']:
            _issue(errors, 'negocio.csv', row_n, 'nombre', 'El nombre comercial es obligatorio')
        if not SLUG.fullmatch(row['slug']):
            _issue(errors, 'negocio.csv', row_n, 'slug', 'El slug usa minúsculas, números y guiones (1 a 60)')
        if not re.fullmatch(r'[A-Z]{3}', row['moneda']):
            _issue(errors, 'negocio.csv', row_n, 'moneda', 'La moneda es un código ISO de 3 letras')
        _zone(row['zona_horaria'], errors, 'negocio.csv', row_n, 'zona_horaria')
        if row['whatsapp'] and not PHONE.fullmatch(row['whatsapp']):
            _issue(errors, 'negocio.csv', row_n, 'whatsapp', 'WhatsApp: 10 a 15 dígitos, con + opcional')
        if not row['cobertura_menu']:
            _issue(warnings, 'negocio.csv', row_n, 'cobertura_menu', 'Conviene declarar qué parte del menú cubre este intake')
    if len(tables['branding']) == 1:
        row_n, row = tables['branding'][0]
        branding = {
            'name': row['nombre'], 'tagline': row['eslogan'], 'description': row['descripcion'],
            'logo': row['logo'], 'email': row['correo'], 'whatsapp': row['whatsapp'], 'website': row['sitio'],
            'colors': {
                'cream': row['color_crema'], 'ink': row['color_tinta'], 'sun': row['color_sol'],
                'orange': row['color_acento'], 'green': row['color_fondo'],
            },
        }
        if not row['nombre']:
            _issue(errors, 'branding.csv', row_n, 'nombre', 'Falta el nombre visible')
        for key, value in branding['colors'].items():
            if value and not HEX.fullmatch(value):
                _issue(errors, 'branding.csv', row_n, key, 'El color debe ser #RRGGBB')
        if row['whatsapp'] and not PHONE.fullmatch(row['whatsapp']):
            _issue(errors, 'branding.csv', row_n, 'whatsapp', 'WhatsApp: 10 a 15 dígitos, con + opcional')

    branches, categories = [], []
    branch_ids, category_ids = set(), set()
    for row_n, row in tables['sedes']:
        if not SLUG.fullmatch(row['id']):
            _issue(errors, 'sedes.csv', row_n, 'id', 'Id de sede inválido')
        elif row['id'] in branch_ids:
            _issue(errors, 'sedes.csv', row_n, 'id', 'Id de sede repetido')
        branch_ids.add(row['id'])
        if not row['nombre']:
            _issue(errors, 'sedes.csv', row_n, 'nombre', 'Falta el nombre de la sede')
        _zone(row['zona_horaria'], errors, 'sedes.csv', row_n, 'zona_horaria')
        hours = parse_hours(row['horario'], errors, row_n)
        if row['whatsapp'] and not PHONE.fullmatch(row['whatsapp']):
            _issue(errors, 'sedes.csv', row_n, 'whatsapp', 'WhatsApp: 10 a 15 dígitos, con + opcional')
        tax = _pesos(row['impuesto_bps'], 'impuesto_bps', 0, 10000, errors, 'sedes.csv', row_n, empty_zero=True)
        packaging = _pesos(row['empaque_mxn'], 'empaque_mxn', 0, 1000, errors, 'sedes.csv', row_n, empty_zero=True)
        capacity = _pesos(row['capacidad'], 'capacidad', 1, 1000, errors, 'sedes.csv', row_n, empty_zero=False) if row['capacidad'] else 12
        if not row['capacidad']:
            _issue(warnings, 'sedes.csv', row_n, 'capacidad', 'Sin capacidad declarada; se propone 12 y queda como supuesto')
        operator = row['operador'] or f'operator-pending-{row["id"]}'
        if operator.startswith('operator-pending'):
            _issue(warnings, 'sedes.csv', row_n, 'operador', 'Sin operador confirmado: los pedidos quedan apagados')
        if not hours:
            _issue(warnings, 'sedes.csv', row_n, 'horario', 'Sin horario utilizable: los pedidos quedan apagados')
        if row['mapas'] and not row['mapas'].startswith('https://'):
            _issue(errors, 'sedes.csv', row_n, 'mapas', 'El mapa debe usar HTTPS')
        branches.append({
            'id': row['id'], 'name': row['nombre'], 'city': row['ciudad'], 'address': row['direccion'],
            'timezone': row['zona_horaria'] or 'America/Cancun', 'hours': hours,
            'whatsapp': row['whatsapp'] or None, 'phone': row['telefono'] or None,
            'operator_id': operator, 'tax_rate_bps': tax or 0, 'tax_verified': False,
            'packaging_flat_cents': (packaging or 0) * 100, 'packaging_verified': False,
            'capacity_per_slot': capacity or 12, 'capacity_is_assumption': not row['capacidad'],
            'maps_url': row['mapas'], 'website': row['sitio'], 'source_id': row['fuente'],
            'status': 'unverified', 'verified': False, 'ordering_enabled': False, 'paused': False,
            'delivery_zones': [],
        })
    for row_n, row in tables['categorias']:
        if not SLUG.fullmatch(row['id']):
            _issue(errors, 'categorias.csv', row_n, 'id', 'Id de categoría inválido')
        elif row['id'] in category_ids:
            _issue(errors, 'categorias.csv', row_n, 'id', 'Id de categoría repetido')
        category_ids.add(row['id'])
        if not row['nombre']:
            _issue(errors, 'categorias.csv', row_n, 'nombre', 'Falta el nombre')
        categories.append({'id': row['id'], 'name': row['nombre'], 'name_en': row['nombre_en']})

    grouped = {}
    option_count = 0
    for row_n, row in tables['productos']:
        key = row['id'] or row['slug'] or row['sku']
        if not key or not SLUG.fullmatch(key):
            _issue(errors, 'productos.csv', row_n, 'id', 'Hace falta id, slug o sku estable (minúsculas, números y guiones)')
            continue
        if row['id'] and not SLUG.fullmatch(row['id']):
            _issue(errors, 'productos.csv', row_n, 'id', 'Id de producto inválido')
        if row['categoria'] not in category_ids:
            _issue(errors, 'productos.csv', row_n, 'categoria', 'La categoría no existe en categorias.csv')
        seats = [part for part in row['sedes'].split('|') if part]
        if not seats:
            _issue(errors, 'productos.csv', row_n, 'sedes', 'Indica al menos una sede, separada por |')
        for seat in seats:
            if seat not in branch_ids:
                _issue(errors, 'productos.csv', row_n, 'sedes', f'Sede desconocida: {seat}')
        if not row['nombre']:
            _issue(errors, 'productos.csv', row_n, 'nombre', 'Falta el nombre')
        price = _pesos(row['precio_mxn'], 'precio_mxn', 0, 10000, errors, 'productos.csv', row_n)
        packaging = _pesos(row['empaque_mxn'], 'empaque_mxn', 0, 1000, errors, 'productos.csv', row_n, empty_zero=True)
        if not row['fuente'] or not _valid_date(row['observado']):
            _issue(errors, 'productos.csv', row_n, 'fuente', 'Cada producto necesita fuente y fecha observada AAAA-MM-DD')
        page = row['pagina']
        if page and not re.fullmatch(r'\d+', page):
            _issue(errors, 'productos.csv', row_n, 'pagina', 'La página debe ser un entero')
        modifiers = parse_options(row['opciones'], errors, row_n)
        option_count += sum(len(group['options']) for group in modifiers)
        _issue(warnings, 'productos.csv', row_n, 'precio_mxn', 'Precio sin verificar: no está aprobado para venta')
        item = grouped.get(key)
        if item is None:
            grouped[key] = {
                'id': key, 'sku': row['sku'] or key, 'slug': row['slug'] or key,
                'branch_ids': seats, 'category_id': row['categoria'], 'name': row['nombre'],
                'name_en': row['nombre_en'], 'description': row['descripcion'], 'description_en': row['descripcion_en'],
                'price_cents': None if price is None else price * 100,
                'packaging_cents': (packaging or 0) * 100, 'modifiers': modifiers,
                'branch_overrides': {}, 'source_id': row['fuente'],
                'source_page': int(page) if page.isdigit() else None,
                'source_observed_at': row['observado'], 'price_verified': False, 'publication_status': 'draft',
            }
            continue
        for seat in seats:
            if seat not in item['branch_ids']:
                item['branch_ids'].append(seat)
        if price is not None and item['price_cents'] is not None and price * 100 != item['price_cents']:
            for seat in seats:
                item['branch_overrides'][seat] = {'price_cents': price * 100}
            _issue(warnings, 'productos.csv', row_n, 'precio_mxn', 'El precio cambia entre sedes: se conserva y no se unifica')
        elif price is not None and item['price_cents'] is None:
            item['price_cents'] = price * 100

    products = list(grouped.values())
    skus = [item['sku'] for item in products if item.get('sku')]
    if len(skus) != len(set(skus)):
        _issue(errors, 'productos.csv', 0, 'sku', 'Hay sku repetidos')
    return {
        'mode': 'dry-run', 'ok': not errors, 'wrote': False,
        'counts': {
            'branches': len(branches), 'categories': len(categories),
            'products': len(products), 'options': option_count,
        },
        'errors': errors, 'warnings': warnings, 'prices_unverified': len(products),
        'preview': {'business': business, 'branding': branding, 'branches': branches, 'categories': categories, 'products': products},
        'bundle': {'branches': branches, 'categories': categories, 'products': products, 'business': business, 'branding': branding},
    }


def read_authorizations(path):
    path = Path(path)
    if not path.is_file():
        return []
    records = []
    for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise IntakeError(f'Bitácora inválida en la línea {number}') from exc
        if not isinstance(item, dict):
            raise IntakeError(f'Bitácora inválida en la línea {number}')
        records.append(item)
    return records


def grant_problem(records, authorization_id, action, destination):
    if action not in SENSITIVE_ACTIONS:
        return 'Acción sensible no reconocida.'
    grant = next((row for row in records if row.get('kind') == 'grant' and row.get('id') == authorization_id), None)
    if not grant:
        return 'La autorización no está en la bitácora.'
    if grant.get('action') != action or grant.get('destination') != destination:
        return 'La autorización no corresponde a esta acción y destino.'
    if any(row.get('kind') == 'use' and row.get('authorization_id') == authorization_id for row in records):
        return 'Esa autorización ya se usó.'
    return None


def append_authorization(path, record):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(record, ensure_ascii=False, sort_keys=True) + '\n'
    with path.open('a', encoding='utf-8') as handle:
        handle.write(line)
    return record
