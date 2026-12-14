"""Qué Huevos API domain, transactional catalog, ordering, club and editorial workflows."""
import base64
import csv
import hashlib
import hmac
import io
import json
import math
import mimetypes
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode, urlparse
from zoneinfo import ZoneInfo

from db import Database, dumps, loads
from payments import Stripe
from security import APIError, boolean, email, fail, integer, iso, now, password_hash, password_matches, text, token_hash, uid, verify_stripe_signature

STAFF = {'owner', 'manager', 'editor', 'kitchen', 'driver'}
ROLES = STAFF | {'customer'}
COMPLETE = {'delivered', 'collected'}
TERMINAL = COMPLETE | {'cancelled', 'expired'}
WEEKDAYS = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']
SENSITIVE_ACTIONS = {'publish', 'import_production', 'price_change', 'send_message', 'point_domain'}
DEFAULT_BRAND = {
    'name': 'Restaurante', 'wordmark': '', 'slug': 'restaurante', 'tagline': '', 'tagline_en': '',
    'description': '', 'kicker': '', 'region': '', 'logo': '/assets/egg.svg', 'theme_color': '#242720',
    'colors': {}, 'contact': {'order_greeting': 'Hola {name}, mi pedido es {number}.'}, 'social': [], 'channels': [],
    'order_links': {}, 'ticker': [], 'footer_places': '', 'footer_line': '',
    'database_file': 'restaurant.sqlite3', 'orders_export': 'orders.csv', 'demo_email_domain': 'demo.local',
    'credentials_heading': 'SOLO DEMOSTRACIÓN', 'currency': 'MXN', 'locale': 'es-MX',
    'license_capture_approved': False,
}

def merge_brand(app_dir, seed):
    """La marca visible sale de brand.json y del seed. El código no fija el nombre del cliente."""
    file_brand = {}
    path = Path(app_dir) / 'config' / 'brand.json'
    if path.is_file():
        file_brand = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(file_brand, dict):
            raise ValueError('brand.json debe ser un objeto.')
    seed_brand = seed.get('brand') if isinstance(seed.get('brand'), dict) else {}
    merged = {**DEFAULT_BRAND, **seed_brand, **file_brand}
    for key in ('colors', 'contact'):
        merged[key] = {**(DEFAULT_BRAND.get(key) or {}), **(seed_brand.get(key) or {}), **(file_brand.get(key) or {})}
    if not merged.get('wordmark'):
        merged['wordmark'] = str(merged.get('name') or 'RESTAURANTE').upper()
    filename = merged.get('database_file') or 'restaurant.sqlite3'
    if not isinstance(filename, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,79}', filename):
        raise ValueError('database_file de la marca es inválido.')
    merged['database_file'] = filename
    return merged

def normalize_base_url(value, demo):
    """Use a configured public origin; never infer it from proxy/client headers."""
    if not isinstance(value, str) or not value or any(c.isspace() or ord(c) < 32 for c in value) or any(c in value for c in '\\?#'):
        raise ValueError('QH_BASE_URL debe ser un origen HTTP(S) válido, sin ruta ni credenciales.')
    try:
        parsed = urlparse(value)
        host, port = parsed.hostname, parsed.port
    except ValueError:
        raise ValueError('QH_BASE_URL contiene un host o puerto inválido.') from None
    if (parsed.scheme not in ('http', 'https') or not host or parsed.username is not None
            or parsed.password is not None or parsed.path not in ('', '/') or parsed.params
            or (port is not None and not 1 <= port <= 65535)):
        raise ValueError('QH_BASE_URL debe ser un origen HTTP(S) válido, sin ruta ni credenciales.')
    if parsed.scheme != 'https' and (not demo or host not in ('127.0.0.1', 'localhost', '::1')):
        raise ValueError('QH_BASE_URL requiere HTTPS; HTTP solo se admite en demo sobre loopback.')
    host = '[' + host + ']' if ':' in host else host
    suffix = ':' + str(port) if port and port != (443 if parsed.scheme == 'https' else 80) else ''
    return parsed.scheme + '://' + host + suffix

class Response:
    def __init__(self, body=None, status=200, headers=None):
        self.body, self.status, self.headers = body if body is not None else {}, status, headers or {}

class Context:
    def __init__(self, db, session, user, owner, client_ip):
        self.db, self.session, self.user, self.owner, self.client_ip = db, session, user, owner, client_ip
        self.cookie_token = None

class Application:
    def __init__(self, data_dir, seed_path=None, demo=False, project_dir=None, base_url='http://127.0.0.1:8108', env=None):
        self.demo = demo
        self.mode = 'demo' if demo else 'production'
        self.project_dir = Path(project_dir or Path(__file__).resolve().parents[2]).resolve()
        self.app_dir = self.project_dir / 'app'
        self.env = dict(os.environ if env is None else env)
        self.base_url = normalize_base_url(base_url, demo)
        self.secure_transport = self.base_url.startswith('https://')
        if not demo:
            if len(self.env.get('QH_SECRET', '')) < 32:
                raise ValueError('Production requiere QH_SECRET de al menos 32 caracteres.')
        self.seed_path = Path(seed_path or self.app_dir / 'config' / 'seed.json')
        seed_config = json.loads(self.seed_path.read_text())
        self.brand = merge_brand(self.app_dir, seed_config)
        ids = [b.get('id') for b in seed_config.get('branches', [])]
        if not ids or any(not isinstance(b, str) or not re.fullmatch(r'[a-z0-9-]{1,60}', b) for b in ids) or len(ids) != len(set(ids)):
            raise ValueError('Se requieren IDs de sucursales únicos y válidos.')
        self.branch_ids = set(ids)
        self.default_branch = ids[0]
        self.stripe = Stripe(self.base_url, self.env)
        if demo and self.stripe.key.startswith('sk_live_'):
            raise ValueError('Demo nunca admite claves Stripe live.')
        self.storage = Database(data_dir, self.brand['database_file'])
        with self.storage.transaction() as db:
            mode = db.execute("SELECT value FROM meta WHERE key='mode'").fetchone()
            if mode and mode['value'] != self.mode:
                raise ValueError('Datos demo y producción deben usar directorios separados.')
            db.execute("INSERT OR IGNORE INTO meta VALUES('mode',?)", (self.mode,))
            if not db.execute('SELECT 1 FROM branches LIMIT 1').fetchone():
                if not self.seed_path.is_file():
                    raise ValueError('Falta config/seed.json; no se crean sucursales o precios ficticios.')
                self.seed(db, json.loads(self.seed_path.read_text()))
            self.create_accounts(db)
            self.import_media(db)

    def seed(self, db, seed):
        for branch in seed['branches']:
            if branch['id'] not in self.branch_ids:
                raise ValueError('Sucursal no canónica en seed.')
            branch = dict(branch)
            branch.setdefault('verified', False)
            branch.setdefault('capacity_per_slot', 12)
            branch.setdefault('paused', False)
            branch.setdefault('ordering_enabled', False)
            branch.setdefault('delivery_zones', [])
            branch.setdefault('hours', {})
            self.validate_branch(branch)
            db.execute('INSERT INTO branches(id,data) VALUES(?,?)', (branch['id'], dumps(branch)))
        for category in seed.get('categories', []):
            db.execute('INSERT INTO categories VALUES(?,?)', (category['id'], dumps(category)))
        for product in seed.get('products', []):
            self.validate_product(product, db)
            db.execute('INSERT INTO products(id,data) VALUES(?,?)', (product['id'], dumps(product)))
            for branch in seed['branches']:
                offer = {**product, **product.get('branch_overrides', {}).get(branch['id'], {})}
                db.execute('INSERT INTO offers(branch_id,product_id,price_cents,available,stock,price_verified) VALUES(?,?,?,?,?,?)',
                    (branch['id'], product['id'], offer.get('price_cents', 0), int(offer.get('available', True)), offer.get('stock'), int(offer.get('price_verified', False))))
        loyalty = seed.get('loyalty', {})
        loyalty = {'earn_every_cents': 1000, 'point_value_cents': 100, 'max_discount_percent': 20, 'rewards': [], **loyalty}
        integer(loyalty['earn_every_cents'], 'earn_every_cents', 1)
        integer(loyalty['point_value_cents'], 'point_value_cents', 1)
        integer(loyalty['max_discount_percent'], 'max_discount_percent', 0, 100)
        db.execute("INSERT INTO meta VALUES('loyalty',?)", (dumps(loyalty),))
        content = seed.get('content', {})
        if 'es' not in content and 'en' not in content:
            content = {'es': content, 'en': content}
        for lang in ('es', 'en'):
            version_id = uid('ver_')
            db.execute('INSERT INTO content_versions VALUES(?,?,?,?,?,?,?,?)',
                (version_id, 'global', lang, 1, dumps(content.get(lang, content.get('es', {}))), 'published', None, now()))
            db.execute('INSERT INTO cms VALUES(?,?,?,?,?)', ('global', lang, version_id, 1, version_id))

    def create_accounts(self, db):
        if db.execute('SELECT 1 FROM users LIMIT 1').fetchone():
            return
        credentials = []
        if self.demo:
            for role in ('owner', 'manager', 'editor', 'kitchen', 'driver', 'customer'):
                password = secrets.token_urlsafe(15)
                mail = role + '@' + (self.brand.get('demo_email_domain') or 'demo.local')
                branches = [] if role in ('owner', 'customer') else [self.default_branch]
                db.execute('INSERT INTO users VALUES(?,?,?,?,?,?,1,0,?)',
                    (uid('usr_'), mail, 'Demo ' + role, password_hash(password), role, dumps(branches), now()))
                credentials.append(f'{role}: {mail} | {password}')
            destination = self.storage.directory / 'ACCESOS-LOCALES.txt'
            fd = os.open(destination, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'w') as handle:
                handle.write(str(self.brand.get('credentials_heading') or 'SOLO DEMOSTRACIÓN') + '\nNo publicar ni compartir este archivo.\n\n' + '\n'.join(credentials) + '\n')
        else:
            mail = email(self.env.get('QH_ADMIN_EMAIL', ''))
            password = self.env.get('QH_ADMIN_PASSWORD', '')
            db.execute('INSERT INTO users VALUES(?,?,?,?,?,?,1,0,?)',
                (uid('usr_'), mail, 'Administrador', password_hash(password), 'owner', '[]', now()))

    def import_media(self, db):
        manifest_path = self.project_dir / 'media-hub' / 'data' / 'manifest.json'
        if not manifest_path.is_file():
            return
        fingerprint = str(manifest_path.stat().st_mtime_ns)
        old = db.execute("SELECT value FROM meta WHERE key='media_import_mtime'").fetchone()
        if old and old['value'] == fingerprint:
            return
        manifest = json.loads(manifest_path.read_text())
        for item in manifest.get('items', []):
            for asset in item.get('assets', []):
                if asset.get('download_status') != 'downloaded' or not asset.get('local_path'):
                    continue
                path = (self.project_dir / 'media-hub' / asset['local_path']).resolve()
                if not path.is_relative_to(self.project_dir / 'media-hub' / 'media') or not path.is_file():
                    continue
                media_id = 'mh_' + hashlib.sha256(str(asset.get('id', path)).encode()).hexdigest()[:24]
                thumbnail = asset.get('preview_path')
                thumbnail = str((self.project_dir / 'media-hub' / thumbnail).resolve()) if thumbnail else str(path)
                if not Path(thumbnail).is_relative_to(self.project_dir / 'media-hub'):
                    thumbnail = str(path)
                db.execute('INSERT OR IGNORE INTO media VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                    (media_id, 'video' if asset.get('kind') == 'video' else 'image', str(path), thumbnail,
                     item.get('alt', ''), dumps(item.get('tags', [])), dumps([b for b in item.get('branch_ids', []) if b in self.branch_ids]),
                     'pending_review', '', item.get('post_url', ''), '', mimetypes.guess_type(path)[0] or 'application/octet-stream',
                     asset.get('sha256'), 'media-hub', now()))
        db.execute("INSERT OR REPLACE INTO meta VALUES('media_import_mtime',?)", (fingerprint,))

    def new_session(self, db, user_id=None):
        token = secrets.token_urlsafe(32)
        hashed = token_hash(token)
        csrf = secrets.token_urlsafe(32)
        db.execute('INSERT INTO sessions VALUES(?,?,?,?)', (hashed, user_id, csrf, time.time() + (28800 if user_id else 7200)))
        return token, dict(db.execute('SELECT * FROM sessions WHERE token_hash=?', (hashed,)).fetchone())

    def user_json(self, user):
        if not user:
            return None
        return {k: user[k] for k in ('id', 'name', 'email', 'role')} | {'branch_ids': loads(user['branch_ids'])}

    def current_user(self, session_token):
        if not session_token:
            return None
        with self.storage.transaction() as db:
            row = db.execute('SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires_at>? AND u.active=1', (token_hash(session_token), time.time())).fetchone()
            return self.user_json(row)

    def request(self, method, path, query=None, body=None, session_token='', csrf='', headers=None, raw=b'', client_ip='127.0.0.1'):
        headers, query = {str(k).lower(): v for k,v in (headers or {}).items()}, query or {}
        cookie = None
        try:
            with self.storage.transaction() as db:
                if path == '/webhooks/stripe' and method == 'POST':
                    return Response(self.webhook(db, raw, headers.get('stripe-signature', '')))
                session = db.execute('SELECT * FROM sessions WHERE token_hash=? AND expires_at>?', (token_hash(session_token), time.time())).fetchone() if session_token else None
                if not session:
                    cookie, session = self.new_session(db)
                user = db.execute('SELECT * FROM users WHERE id=? AND active=1', (session['user_id'],)).fetchone() if session['user_id'] else None
                if session['user_id'] and not user:
                    db.execute('DELETE FROM sessions WHERE token_hash=?', (session['token_hash'],))
                    cookie, session = self.new_session(db)
                ctx = Context(db, session, user, 'user:' + user['id'] if user else 'session:' + session['token_hash'], client_ip)
                if method not in ('GET', 'HEAD'):
                    origin = headers.get('origin')
                    if origin and origin.rstrip('/') != self.base_url:
                        fail(403, 'origin', 'Origen no permitido.')
                    if not csrf or not hmac.compare_digest(csrf, session['csrf']):
                        fail(403, 'csrf', 'Actualiza la sesión antes de realizar esta acción.')
                    if not isinstance(body, dict):
                        fail(400, 'json_object', 'Se requiere un objeto JSON.')
                self.cleanup(db)
                result = self.dispatch(ctx, method, path, query, body or {})
                response = result if isinstance(result, Response) else Response(result)
                cookie = ctx.cookie_token or cookie
                if cookie:
                    response.headers['Set-Cookie'] = self.cookie_header(cookie)
                return response
        except APIError as error:
            payload = {'error': {'code': error.code, 'message': error.message}}
            if error.details is not None:
                payload['error']['details'] = error.details
            response = Response(payload, error.status)
            # An invalid request never persists an anonymous session or advertises its token.
            return response
        except sqlite3.IntegrityError:
            return Response({'error': {'code': 'conflict', 'message': 'La operación entra en conflicto con el estado actual.'}}, 409)

    def cookie_header(self, token):
        return 'qh_session=' + token + '; Path=/; HttpOnly; SameSite=Lax; Max-Age=28800' + ('; Secure' if self.secure_transport else '')

    def require(self, ctx, roles=None, branch=None):
        if not ctx.user:
            fail(401, 'authentication', 'Inicia sesión para continuar.')
        if roles is not None and ctx.user['role'] not in roles:
            fail(403, 'role', 'Tu rol no permite esta acción.')
        if branch and ctx.user['role'] != 'owner' and branch not in loads(ctx.user['branch_ids']):
            fail(403, 'branch_scope', 'No tienes acceso a esta sucursal.')

    def branch(self, db, branch_id):
        branch_id = text(branch_id, 'branch_id', 100, True)
        row = db.execute('SELECT * FROM branches WHERE id=?', (branch_id,)).fetchone()
        if not row:
            fail(404, 'branch', 'Sucursal no encontrada.')
        return loads(row['data']) | {'version': row['version']}

    def permitted_branches(self, ctx, requested=None, roles=None):
        self.require(ctx, roles or {'owner', 'manager'})
        branches = [r['id'] for r in ctx.db.execute('SELECT id FROM branches')] if ctx.user['role'] == 'owner' else loads(ctx.user['branch_ids'])
        if requested:
            self.branch(ctx.db, requested)
            self.require(ctx, roles or {'owner', 'manager'}, requested)
            return [requested]
        return branches

    def audit(self, ctx, action, entity_id=None, branch_id=None, details=None):
        ctx.db.execute('INSERT INTO audit(actor_id,branch_id,action,entity_id,details,created_at) VALUES(?,?,?,?,?,?)',
            (ctx.user['id'] if ctx.user else None, branch_id, action, entity_id, dumps(details or {}), now()))

    def event(self, db, name, order=None, event_id=None, properties=None, branch_id=None):
        properties = properties or {}
        allowed = {'amount_cents', 'currency', 'points', 'result', 'product_id', 'quantity'}
        if set(properties) - allowed:
            raise ValueError('PII/unknown analytics property rejected')
        db.execute('INSERT OR IGNORE INTO events VALUES(?,?,?,?,?,?,?,?,?)',
            (event_id or uid('evt_'), name, order['branch_id'] if order else branch_id, order['id'] if order else None,
             order['modality'] if order else None, order['payment_method'] if order else 'web', None, dumps(properties), now()))

    def loyalty(self, db):
        return loads(db.execute("SELECT value FROM meta WHERE key='loyalty'").fetchone()['value']) | {'mode': self.mode}

    def balance(self, db, user_id):
        return db.execute('SELECT COALESCE(SUM(points),0) AS total FROM ledger WHERE user_id=?', (user_id,)).fetchone()['total']

    def ledger(self, db, order, points, kind, event_key):
        if not order['user_id'] or not points:
            return
        db.execute('INSERT OR IGNORE INTO ledger VALUES(?,?,?,?,?,?,?,?)',
            (uid('pts_'), order['user_id'], order['branch_id'], order['id'], points, kind, event_key, now()))

    def dispatch(self, ctx, method, path, q, body):
        if path == '/license-leads' or path.startswith('/admin/license-leads'):
            return self.license_leads(ctx, method, path, body)
        if path == '/events' and method == 'POST':
            return self.track_event(ctx, body)
        if method == 'GET' and path == '/session':
            return {'user': self.user_json(ctx.user), 'csrf_token': ctx.session['csrf'], 'mode': self.mode}
        if path.startswith('/auth/'):
            return self.auth(ctx, method, path, body)
        if method == 'GET' and path == '/bootstrap':
            branch_id = q.get('branch_id', self.default_branch)
            branch = self.branch(ctx.db, branch_id)
            products = self.catalog(ctx.db, branch_id)['products']
            content = self.published_content(ctx.db, branch_id, q.get('lang', 'es'))
            return {'mode': self.mode, 'brand': self.brand, 'branches': [loads(r['data']) for r in ctx.db.execute('SELECT data FROM branches')],
                'branch': branch, 'categories': self.catalog(ctx.db, branch_id)['categories'], 'products': products,
                'content': content, 'loyalty': self.loyalty(ctx.db), 'payment_methods': self.payment_methods(branch),
                'payment_mode': 'demo' if self.demo else self.stripe.mode if self.stripe.configured else 'unconfigured'}
        if method == 'GET' and path == '/slots':
            return {'items': self.slots(ctx.db, q.get('branch_id', ''), q.get('modality', 'pickup'))}
        if method == 'POST' and path == '/quotes':
            return self.create_quote(ctx, body)
        if method == 'POST' and path == '/orders':
            return self.create_order(ctx, body)
        match = re.fullmatch(r'/orders/([A-Za-z0-9_-]+)(/checkout)?', path)
        if match:
            order = self.order_by_token(ctx.db, match[1])
            if method == 'GET' and not match[2]:
                return self.public_order(ctx.db, order)
            if method == 'POST' and match[2]:
                return self.checkout(ctx, order)
        match = re.fullmatch(r'/demo-payments/([A-Za-z0-9_-]+)', path)
        if method == 'POST' and match:
            if not self.demo:
                fail(404, 'not_found', 'Ruta no encontrada.')
            order = self.order_by_token(ctx.db, match[1])
            if order['owner'] != ctx.owner:
                fail(403, 'order_owner', 'Esta sesión no creó el pedido.')
            if order['payment_method'] != 'stripe':
                fail(409, 'payment_method', 'El pedido no usa pago en línea.')
            if body.get('result') not in ('paid', 'failed'):
                fail(400, 'result', 'Resultado de simulación inválido.')
            if body['result'] == 'paid':
                self.confirm_payment(ctx.db, order, order['total_cents'], 'demo', 'demo-' + order['id'])
            elif order['paid_cents'] == 0:
                ctx.db.execute("UPDATE orders SET payment_status='failed',updated_at=? WHERE id=?", (now(), order['id']))
            return self.public_order(ctx.db, self.order_by_token(ctx.db, match[1])) | {'mode': 'demo'}
        if path == '/club' and method == 'GET':
            return self.club(ctx)
        if path == '/club/consents' and method == 'POST':
            self.require(ctx, {'customer'})
            marketing = boolean(body.get('marketing'), 'marketing')
            ctx.db.execute('UPDATE users SET marketing_consent=? WHERE id=?', (int(marketing), ctx.user['id']))
            self.audit(ctx, 'consent.marketing', ctx.user['id'], details={'marketing': marketing})
            return {'marketing': marketing}
        if path == '/surveys' and method == 'POST':
            return self.survey(ctx, body)
        if path.startswith('/admin/'):
            return self.admin(ctx, method, path, q, body)
        if path.startswith('/cms/'):
            return self.cms(ctx, method, path, q, body)
        fail(404, 'not_found', 'Ruta no encontrada.')

    def limit_public(self, ctx, purpose, limit):
        key = purpose + ':' + hashlib.sha256(ctx.client_ip.encode()).hexdigest()
        row = ctx.db.execute('SELECT * FROM attempts WHERE key=?', (key,)).fetchone()
        stamp = time.time()
        if row and stamp - row['started'] < 900:
            if row['count'] >= limit:
                fail(429, 'rate_limit', 'Espera unos minutos antes de volver a intentarlo.')
            ctx.db.execute('UPDATE attempts SET count=count+1 WHERE key=?', (key,))
        else:
            ctx.db.execute('INSERT OR REPLACE INTO attempts VALUES(?,1,?)', (key, stamp))

    def license_leads(self, ctx, method, path, body):
        """Local lead collection, separate from restaurant customers. No messaging."""
        if path == '/license-leads' and method == 'POST':
            if not self.demo and not self.brand.get('license_capture_approved'):
                fail(503, 'license_disabled', 'La recepción de solicitudes está pendiente de activación.')
            allowed = {'name', 'email', 'phone', 'city', 'experience', 'timeline', 'budget', 'consent', 'marketing', 'idempotency_key', 'website'}
            if set(body) - allowed or body.get('website'):
                fail(400, 'lead_fields', 'Revisa los campos de la solicitud.')
            if body.get('consent') is not True:
                fail(400, 'consent', 'Se requiere consentimiento para gestionar esta solicitud.')
            key = text(body.get('idempotency_key', ''), 'idempotency_key', 120, True)
            if len(key) < 8:
                fail(400, 'idempotency_key', 'Clave de solicitud inválida.')
            digest = hashlib.sha256(dumps(body).encode()).hexdigest()
            previous = ctx.db.execute('SELECT * FROM license_leads WHERE owner=? AND idempotency_key=?', (ctx.owner, key)).fetchone()
            if previous:
                if previous['payload_hash'] != digest:
                    fail(409, 'idempotency_conflict', 'La clave ya corresponde a otra solicitud.')
                return {'id': previous['id'], 'status': previous['status'], 'mode': self.mode}
            data = {k: text(body.get(k, ''), k, maximum, True) for k, maximum in [('name', 120), ('city', 120)]}
            data['email'] = email(body.get('email', ''))
            phone = text(body.get('phone', ''), 'phone', 20, True)
            if not re.fullmatch(r'\+?[0-9 ()-]{10,20}', phone):
                fail(400, 'phone', 'Indica un teléfono válido.')
            data['phone'] = phone
            for field, values in {'experience': ['first', 'operator', 'investor'], 'timeline': ['exploring', '3-6-months', '6-12-months'], 'budget': ['not-defined', '2.5-3.5m', '3.6-4.6m', 'over-5m']}.items():
                if body.get(field) not in values:
                    fail(400, field, 'Selecciona una opción válida.')
                data[field] = body[field]
            data.update(consent=True, marketing=boolean(body.get('marketing', False), 'marketing'), consent_version='pilot-2026-12-14', consent_at=now(), mode=self.mode)
            self.limit_public(ctx, 'license', 5)
            lead_id, stamp = uid('lead_'), now()
            ctx.db.execute('INSERT INTO license_leads VALUES(?,?,?,?,1,?,?,?,?)', (lead_id, ctx.owner, dumps(data), 'new', key, digest, stamp, stamp))
            self.event(ctx.db, 'license_submitted', event_id='license:' + lead_id)
            return Response({'id': lead_id, 'status': 'new', 'mode': self.mode, 'message': 'Solicitud guardada en esta demostración. No se ha enviado a la marca.'}, 201)
        self.require(ctx, {'owner'})
        if path == '/admin/license-leads' and method == 'GET':
            return {'items': [dict(r) | {'data': loads(r['data'])} for r in ctx.db.execute('SELECT id,data,status,version,created_at,updated_at FROM license_leads ORDER BY created_at DESC LIMIT 500')], 'mode': self.mode}
        match = re.fullmatch(r'/admin/license-leads/(lead_[A-Za-z0-9_-]+)', path)
        if match and method == 'PATCH':
            if set(body) - {'status', 'expected_version'}:
                fail(400, 'lead_fields', 'Solo se permite actualizar el estado y la versión.')
            row = ctx.db.execute('SELECT * FROM license_leads WHERE id=?', (match[1],)).fetchone()
            if not row:
                fail(404, 'lead', 'Solicitud no encontrada.')
            version = integer(body.get('expected_version'), 'expected_version', 1)
            if version != row['version']:
                fail(409, 'lead_conflict', 'La solicitud cambió. Recarga para compararla.')
            transitions = {'new': {'reviewing', 'closed'}, 'reviewing': {'qualified', 'closed'}, 'qualified': {'meeting', 'closed'}, 'meeting': {'closed'}, 'closed': {'reviewing'}}
            if body.get('status') not in transitions[row['status']]:
                fail(409, 'lead_transition', 'Transición de seguimiento no permitida.')
            ctx.db.execute('UPDATE license_leads SET status=?,version=version+1,updated_at=? WHERE id=?', (body['status'], now(), match[1]))
            self.audit(ctx, 'license.status', match[1], details={'from': row['status'], 'to': body['status']})
            return {'id': match[1], 'status': body['status'], 'version': version + 1}
        fail(404, 'not_found', 'Ruta no encontrada.')

    def track_event(self, ctx, body):
        if set(body) - {'name', 'branch_id', 'channel'}:
            fail(400, 'event_fields', 'Los eventos no admiten datos de contacto.')
        if body.get('name') not in {'menu_view', 'branch_selected', 'official_order_click', 'directions_click', 'license_view', 'license_start', 'social_click'}:
            fail(400, 'event_name', 'Evento no reconocido.')
        branch = body.get('branch_id')
        if branch is not None and branch not in self.branch_ids:
            fail(400, 'branch', 'Sucursal no válida.')
        channel = body.get('channel', 'local')
        if channel not in {'local', 'whatsapp', 'rappi', 'maps', 'instagram', 'facebook', 'tiktok', 'youtube'}:
            fail(400, 'channel', 'Canal no reconocido.')
        self.limit_public(ctx, 'events', 120)
        ctx.db.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?,?,?)', (uid('evt_'), body['name'], branch, None, None, channel, None, '{}', now()))
        return {'recorded': True, 'mode': self.mode}

    def auth(self, ctx, method, path, body):
        if method != 'POST':
            fail(405, 'method', 'Método no permitido.')
        if path == '/auth/logout':
            ctx.db.execute('DELETE FROM sessions WHERE token_hash=?', (ctx.session['token_hash'],))
            ctx.cookie_token, session = self.new_session(ctx.db)
            return {'user': None, 'csrf_token': session['csrf']}
        mail = email(body.get('email', ''))
        throttle = hashlib.sha256((ctx.client_ip + '|' + mail).encode()).hexdigest()
        attempt = ctx.db.execute('SELECT * FROM attempts WHERE key=?', (throttle,)).fetchone()
        if attempt and time.time() - attempt['started'] < 900 and attempt['count'] >= 10:
            fail(429, 'login_rate', 'Demasiados intentos. Espera 15 minutos.')
        if path == '/auth/register':
            name = text(body.get('name', ''), 'name', 120, True)
            if ctx.db.execute('SELECT id FROM users WHERE email=?', (mail,)).fetchone():
                fail(409, 'email_exists', 'Ya existe una cuenta con este correo.')
            marketing = boolean(body.get('marketing_consent', False), 'marketing_consent')
            user_id = uid('usr_')
            ctx.db.execute('INSERT INTO users VALUES(?,?,?,?,?,?,1,?,?)',
                (user_id, mail, name, password_hash(body.get('password')), 'customer', '[]', int(marketing), now()))
            user = ctx.db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
            self.audit(ctx, 'customer.register', user_id, details={'marketing_consent': marketing})
        elif path == '/auth/login':
            user = ctx.db.execute('SELECT * FROM users WHERE email=? AND active=1', (mail,)).fetchone()
            dummy = 'pbkdf2_sha256$310000$' + '00' * 16 + '$' + '00' * 32
            valid = password_matches(body.get('password'), user['password_hash'] if user else dummy)
            if not user or not valid:
                if not attempt or time.time() - attempt['started'] >= 900:
                    ctx.db.execute('INSERT OR REPLACE INTO attempts VALUES(?,1,?)', (throttle, time.time()))
                else:
                    ctx.db.execute('UPDATE attempts SET count=count+1 WHERE key=?', (throttle,))
                # Persist rate limiting while returning a controlled authentication failure.
                return Response({'error': {'code': 'credentials', 'message': 'Correo o contraseña incorrectos.'}}, 401)
            ctx.db.execute('DELETE FROM attempts WHERE key=?', (throttle,))
        else:
            fail(404, 'not_found', 'Ruta no encontrada.')
        ctx.db.execute('DELETE FROM sessions WHERE token_hash=?', (ctx.session['token_hash'],))
        ctx.cookie_token, session = self.new_session(ctx.db, user['id'])
        return {'user': self.user_json(user), 'csrf_token': session['csrf']}

    def validate_branch(self, branch):
        if branch.get('status', 'unverified') not in ('active', 'unverified', 'temporarily_closed'):
            fail(400, 'branch_status', 'Estado de sucursal inválido.')
        try:
            ZoneInfo(branch.get('timezone', 'America/Cancun'))
        except (ValueError, KeyError):
            fail(400, 'timezone', 'Zona horaria inválida.')
        integer(branch.get('capacity_per_slot', 12), 'capacity_per_slot', 1, 1000)
        integer(branch.get('packaging_flat_cents', 0), 'packaging_flat_cents', 0, 100000)
        hours = branch.get('hours', {})
        if not isinstance(hours, dict) or set(hours) - set(WEEKDAYS):
            fail(400, 'hours', 'Horarios requieren mon..sun.')
        for intervals in hours.values():
            if not isinstance(intervals, list) or len(intervals) > 4:
                fail(400, 'hours', 'Intervalos de horario inválidos.')
            previous = ''
            for interval in intervals:
                if not isinstance(interval, list) or len(interval) != 2 or any(not isinstance(v, str) or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d', v) for v in interval):
                    fail(400, 'hours', 'Usa intervalos HH:MM.')
                if interval[0] >= interval[1] or interval[0] < previous:
                    fail(400, 'hours', 'Horarios superpuestos o invertidos.')
                previous = interval[1]
        zones = branch.get('delivery_zones', [])
        if not isinstance(zones, list) or len(zones) > 100:
            fail(400, 'zones', 'Zonas inválidas.')
        seen = set()
        for zone in zones:
            if not isinstance(zone, dict):
                fail(400, 'zones', 'Zona inválida.')
            if 'verified' in zone:
                boolean(zone['verified'], 'zone.verified')
            zone_id = text(zone.get('id', ''), 'zone.id', 100, True)
            if zone_id in seen:
                fail(400, 'zones', 'ID de zona duplicado.')
            seen.add(zone_id)
            integer(zone.get('fee_cents', 0), 'fee_cents', 0, 100000)
            integer(zone.get('minimum_cents', 0), 'minimum_cents', 0, 1000000)
            cps = zone.get('postal_codes', [])
            if not isinstance(cps, list) or not cps or len(cps) > 1000 or any(not isinstance(cp, str) or not re.fullmatch(r'\d{5}', cp) for cp in cps):
                fail(400, 'postal_codes', 'Zona requiere códigos postales explícitos de 5 dígitos.')
        for flag in ('paused', 'ordering_enabled', 'verified'):
            if flag in branch:
                boolean(branch[flag], flag)
        whatsapp = branch.get('whatsapp')
        if whatsapp and (not isinstance(whatsapp, str) or not re.fullmatch(r'\+?\d{10,15}', whatsapp)):
            fail(400, 'whatsapp', 'WhatsApp requiere número internacional verificado.')

    def validate_product(self, product, db):
        text(product.get('name', ''), 'name', 160, True)
        if not db.execute('SELECT 1 FROM categories WHERE id=?', (product.get('category_id', ''),)).fetchone():
            fail(400, 'category', 'Categoría inválida.')
        if 'price_cents' in product:
            integer(product['price_cents'], 'price_cents', 0, 1000000)
        integer(product.get('packaging_cents', 0), 'packaging_cents', 0, 100000)
        groups = product.get('modifiers', [])
        if not isinstance(groups, list) or len(groups) > 12:
            fail(400, 'modifiers', 'Modificadores inválidos.')
        seen = set()
        for group in groups:
            if not isinstance(group, dict):
                fail(400, 'modifiers', 'Grupo inválido.')
            text(group.get('id', ''), 'modifier.id', 100, True)
            text(group.get('name', ''), 'modifier.name', 160, True)
            options = group.get('options', [])
            if not isinstance(options, list) or not options or len(options) > 50:
                fail(400, 'modifiers', 'Opciones inválidas.')
            low = integer(group.get('min', 1 if group.get('required') else 0), 'modifier.min', 0, len(options))
            high = integer(group.get('max', 1), 'modifier.max', low, len(options))
            if group.get('required') and low == 0:
                fail(400, 'modifiers', 'Un grupo requerido debe tener mínimo 1.')
            for option in options:
                if not isinstance(option, dict):
                    fail(400, 'modifiers', 'Opción inválida.')
                option_id = text(option.get('id', ''), 'option.id', 100, True)
                if option_id in seen:
                    fail(400, 'modifiers', 'IDs de opciones deben ser únicos por producto.')
                seen.add(option_id)
                text(option.get('name', ''), 'option.name', 160, True)
                integer(option.get('price_cents', 0), 'option.price_cents', 0, 100000)

    def operator_matches(self, branch):
        operator = self.env.get('QH_OPERATOR_ID', '')
        return bool(operator and not operator.startswith('operator-pending-') and branch.get('operator_id') == operator)

    def payment_methods(self, branch):
        result = ['cash']
        if branch.get('whatsapp') or (self.demo and branch.get('demo_scenario_enabled') is True):
            result.insert(0, 'whatsapp')
        if self.demo or (self.stripe.configured and self.operator_matches(branch)):
            result.append('stripe')
        return result

    def catalog(self, db, branch_id, admin=False):
        self.branch(db, branch_id)
        products = []
        for row in db.execute('SELECT p.data,p.version AS product_version,p.archived,o.* FROM products p JOIN offers o ON o.product_id=p.id WHERE o.branch_id=? ORDER BY p.rowid', (branch_id,)):
            if row['archived'] and not admin:
                continue
            product = loads(row['data'])
            if not admin and product.get('publication_status') == 'draft':
                continue
            if not admin and product.get('branch_ids') and branch_id not in product['branch_ids']:
                continue
            product.pop('branch_overrides', None)
            product.update({'price_cents': row['price_cents'], 'available': bool(row['available']) and (row['stock'] is None or row['stock'] > 0) and not row['archived'],
                'stock': row['stock'], 'price_verified': bool(row['price_verified']), 'version': row['version'], 'product_version': row['product_version'], 'archived': bool(row['archived'])})
            if not self.demo and not row['price_verified']:
                product['available'] = False
            products.append(product)
        return {'products': products, 'categories': [loads(r['data']) for r in db.execute('SELECT data FROM categories ORDER BY rowid')]}

    def check_ordering(self, branch):
        demo_scenario = self.demo and branch.get('demo_scenario_enabled') is True
        if branch.get('requires_verification_in_demo') and not branch.get('verified') and not demo_scenario:
            fail(409, 'branch_unverified', 'Sucursal está pendiente de confirmar operación.')
        if branch.get('status') == 'temporarily_closed' or branch.get('paused') or not branch.get('ordering_enabled'):
            fail(409, 'branch_unavailable', 'La sucursal no está aceptando pedidos.')
        if not self.demo and not branch.get('tax_verified'):
            fail(409, 'tax_unverified', 'La configuración fiscal de la sucursal requiere validación.')
        if not self.demo and (not branch.get('verified') or branch.get('status') != 'active'):
            fail(409, 'branch_unverified', 'La sucursal requiere verificación operativa.')

    def slots(self, db, branch_id, modality):
        branch = self.branch(db, branch_id)
        if modality not in ('pickup', 'delivery'):
            fail(400, 'modality', 'Modalidad inválida.')
        try:
            self.check_ordering(branch)
        except APIError:
            return []
        if modality == 'delivery' and not branch.get('delivery_zones'):
            return []
        zone = ZoneInfo(branch.get('timezone', 'America/Cancun'))
        local_now = datetime.now(zone)
        start = math.ceil((time.time() + 15 * 60) / 1800) * 1800
        capacity = branch.get('capacity_per_slot', 12)
        items = []
        for stamp in range(start, start + 36 * 3600, 1800):
            local = datetime.fromtimestamp(stamp, zone)
            hhmm = local.strftime('%H:%M')
            intervals = branch.get('hours', {}).get(WEEKDAYS[local.weekday()], [])
            if not any(opening <= hhmm < closing for opening, closing in intervals):
                continue
            slot_id = branch_id + ':' + str(stamp)
            used = db.execute("SELECT COUNT(*) AS n FROM orders WHERE slot_id=? AND status NOT IN ('cancelled','expired')", (slot_id,)).fetchone()['n']
            remaining = max(0, capacity - used)
            if remaining:
                items.append({'id': slot_id, 'label': local.strftime('%d/%m %H:%M'), 'starts_at': iso(stamp), 'remaining': remaining,
                              'timezone': branch.get('timezone'), 'demo': self.demo})
            if len(items) == 24:
                break
        return items

    def create_quote(self, ctx, body):
        allowed = {'branch_id', 'modality', 'items', 'delivery_zone_id', 'address', 'slot_id', 'redeem_points'}
        if set(body) - allowed:
            fail(400, 'unknown_fields', 'La cotización solo acepta productos, opciones y modalidad; los precios los calcula el servidor.')
        branch = self.branch(ctx.db, body.get('branch_id', ''))
        self.check_ordering(branch)
        modality = body.get('modality')
        if modality not in ('pickup', 'delivery'):
            fail(400, 'modality', 'Modalidad inválida.')
        requested = body.get('items')
        if not isinstance(requested, list) or not 1 <= len(requested) <= 50:
            fail(400, 'items', 'Agrega de 1 a 50 líneas de productos.')
        catalog = {p['id']: p for p in self.catalog(ctx.db, branch['id'])['products']}
        lines, subtotal, packaging, quantities = [], 0, branch.get('packaging_flat_cents', 0), {}
        for line in requested:
            if not isinstance(line, dict) or set(line) - {'product_id', 'quantity', 'modifiers'}:
                fail(400, 'line', 'Línea inválida. No se aceptan precios enviados por el cliente.')
            product = catalog.get(text(line.get('product_id', ''), 'product_id', 100, True))
            quantity = integer(line.get('quantity'), 'quantity', 1, 30)
            if not product or not product['available']:
                fail(409, 'product_unavailable', 'Producto no disponible en esta sucursal.')
            quantities[product['id']] = quantities.get(product['id'], 0) + quantity
            if product['stock'] is not None and quantities[product['id']] > product['stock']:
                fail(409, 'stock', 'No hay existencias suficientes.', {'product_id': product['id']})
            selections = line.get('modifiers', [])
            if not isinstance(selections, list) or len(selections) > 50 or any(not isinstance(v, str) for v in selections) or len(set(selections)) != len(selections):
                fail(400, 'modifiers', 'Opciones inválidas o duplicadas.')
            valid, selected, extras = set(), [], 0
            for group in product.get('modifiers', []):
                options = {o['id']: o for o in group['options']}
                valid.update(options)
                chosen = [option for option in selections if option in options]
                if not group.get('min', 1 if group.get('required') else 0) <= len(chosen) <= group.get('max', 1):
                    fail(400, 'modifier_required', 'Revisa las opciones de ' + group['name'] + '.')
                for option_id in chosen:
                    option = options[option_id]
                    selected.append({'id': option_id, 'name': option['name'], 'price_cents': option.get('price_cents', 0)})
                    extras += option.get('price_cents', 0)
            if set(selections) - valid:
                fail(400, 'modifier_unknown', 'Opción no encontrada para este producto.')
            unit = product['price_cents'] + extras
            line_total = unit * quantity
            subtotal += line_total
            packaging += product.get('packaging_cents', 0) * quantity
            lines.append({'product_id': product['id'], 'name': product['name'], 'quantity': quantity,
                'unit_price_cents': unit, 'base_price_cents': product['price_cents'], 'modifiers': selected,
                'total_cents': line_total, 'packaging_cents': product.get('packaging_cents', 0) * quantity,
                'offer_version': product['version'], 'product_version': product['product_version']})
        if sum(quantities.values()) > 100:
            fail(400, 'quantity', 'Máximo 100 unidades por pedido.')
        delivery, address, zone_id = 0, None, None
        if modality == 'delivery':
            address = body.get('address')
            if not isinstance(address, dict) or set(address) - {'postal_code', 'line1', 'reference'}:
                fail(400, 'address', 'Se requiere dirección y código postal.')
            cp = text(address.get('postal_code', ''), 'postal_code', 5, True)
            if not re.fullmatch(r'\d{5}', cp):
                fail(400, 'postal_code', 'Código postal inválido.')
            address = {'postal_code': cp, 'line1': text(address.get('line1', ''), 'line1', 300, True),
                       'reference': text(address.get('reference', ''), 'reference', 300)}
            candidates = [z for z in branch.get('delivery_zones', []) if cp in z.get('postal_codes', []) and (not body.get('delivery_zone_id') or z['id'] == body['delivery_zone_id'])]
            if len(candidates) != 1:
                fail(409, 'delivery_zone', 'No existe una zona única de entrega para este código postal.')
            selected_zone = candidates[0]
            if not self.demo and not selected_zone.get('verified'):
                fail(409, 'delivery_unverified', 'La cobertura de entrega está pendiente de validar.')
            if subtotal < selected_zone.get('minimum_cents', 0):
                fail(409, 'delivery_minimum', 'No se alcanza el mínimo para entrega.', {'minimum_cents': selected_zone['minimum_cents']})
            delivery, zone_id = selected_zone['fee_cents'], selected_zone['id']
        available_slots = self.slots(ctx.db, branch['id'], modality)
        slot_id = body.get('slot_id') or (available_slots[0]['id'] if available_slots else None)
        if not any(slot['id'] == slot_id for slot in available_slots):
            fail(409, 'slot_unavailable', 'El horario ya no está disponible.')
        redeem = integer(body.get('redeem_points', 0), 'redeem_points', 0, 1000000)
        discount = 0
        if redeem:
            self.require(ctx, {'customer'})
            rules = self.loyalty(ctx.db)
            if not self.demo and not rules.get('approved'):
                fail(409, 'loyalty_unapproved', 'Las reglas del Club requieren aprobación comercial.')
            discount = redeem * rules['point_value_cents']
            if discount > subtotal * rules['max_discount_percent'] // 100 or redeem > max(0, self.balance(ctx.db, ctx.user['id'])):
                fail(409, 'points', 'Puntos insuficientes o canje mayor al límite permitido.')
        quote_id = uid('quo_')
        expires = time.time() + 600
        quote = {'id': quote_id, 'expires_at': iso(expires), 'branch_id': branch['id'], 'branch_version': branch['version'],
            'modality': modality, 'items': lines, 'subtotal_cents': subtotal, 'packaging_cents': packaging,
            'delivery_cents': delivery, 'discount_cents': discount, 'total_cents': subtotal + packaging + delivery - discount,
            'currency': 'mxn', 'slot_id': slot_id, 'address': address, 'delivery_zone_id': zone_id, 'redeem_points': redeem,
            'product_tax_cents': 0 if self.demo else ((subtotal - discount) * branch.get('tax_rate_bps', 0) // (10000 + branch.get('tax_rate_bps', 0))),
            'tax_cents': 0 if self.demo else ((subtotal + packaging + delivery - discount) * branch.get('tax_rate_bps', 0) // (10000 + branch.get('tax_rate_bps', 0))),
            'warnings': ['Demostración: horarios, stock, cobertura, capacidad e impuestos deben validarse.'] if self.demo else []}
        if branch.get('access_note'):
            quote['warnings'].append(branch['access_note'])
        ctx.db.execute('INSERT INTO quotes VALUES(?,?,?,?,?,?,NULL)',
            (quote_id, ctx.owner, ctx.user['id'] if ctx.user and ctx.user['role'] == 'customer' else None, branch['id'], dumps(quote), expires))
        self.event(ctx.db, 'checkout_started', branch_id=branch['id'])
        return quote

    def create_order(self, ctx, body):
        key = text(body.get('idempotency_key', ''), 'idempotency_key', 120, True)
        if len(key) < 8:
            fail(400, 'idempotency_key', 'La clave de idempotencia debe tener al menos 8 caracteres.')
        digest = hashlib.sha256(dumps(body).encode()).hexdigest()
        previous = ctx.db.execute('SELECT * FROM orders WHERE idempotency_scope=? AND idempotency_key=?', (ctx.owner, key)).fetchone()
        if previous:
            if previous['payload_hash'] != digest:
                fail(409, 'idempotency_conflict', 'La misma clave no puede usarse con otro pedido.')
            return self.order_created(ctx.db, previous)
        if body.get('consent_privacy') is not True:
            fail(400, 'privacy_consent', 'Confirma el aviso de privacidad para crear el pedido.')
        quote_row = ctx.db.execute('SELECT * FROM quotes WHERE id=?', (text(body.get('quote_id', ''), 'quote_id', 100, True),)).fetchone()
        if not quote_row or quote_row['owner'] != ctx.owner:
            fail(404, 'quote', 'Cotización no encontrada en esta sesión.')
        if quote_row['used_order_id']:
            fail(409, 'quote_used', 'Esta cotización ya tiene un pedido.')
        if quote_row['expires_at'] <= time.time():
            fail(409, 'quote_expired', 'La cotización venció. Cotiza de nuevo.')
        quote = loads(quote_row['data'])
        branch = self.branch(ctx.db, quote['branch_id'])
        self.check_ordering(branch)
        if branch['version'] != quote['branch_version']:
            fail(409, 'quote_stale', 'Cambió la configuración de la sucursal. Cotiza de nuevo.')
        if quote['slot_id'] not in {slot['id'] for slot in self.slots(ctx.db, branch['id'], quote['modality'])}:
            fail(409, 'slot_unavailable', 'El horario ya no tiene cupo. Cotiza de nuevo.')
        payment_method = body.get('payment_method')
        if payment_method not in self.payment_methods(branch):
            fail(400, 'payment_method', 'Método de pago no disponible para esta sucursal.')
        customer = body.get('customer')
        if not isinstance(customer, dict):
            fail(400, 'customer', 'Datos del cliente requeridos.')
        customer = {'name': text(customer.get('name', ''), 'customer.name', 120, True),
                    'phone': text(customer.get('phone', ''), 'customer.phone', 24, True),
                    'email': email(customer['email']) if customer.get('email') else None}
        if not re.fullmatch(r'[+()\d\s-]{8,24}', customer['phone']):
            fail(400, 'phone', 'Teléfono inválido.')
        notes = text(body.get('notes', ''), 'notes', 1000)
        quantities = {}
        for line in quote['items']:
            row = ctx.db.execute('SELECT o.*,p.version AS product_version,p.archived FROM offers o JOIN products p ON p.id=o.product_id WHERE o.branch_id=? AND o.product_id=?', (branch['id'], line['product_id'])).fetchone()
            if not row or not row['available'] or row['archived'] or row['version'] != line['offer_version'] or row['product_version'] != line['product_version'] or (not self.demo and not row['price_verified']):
                fail(409, 'quote_stale', 'Cambió el catálogo. Cotiza de nuevo.')
            quantities[line['product_id']] = quantities.get(line['product_id'], 0) + line['quantity']
        for product_id, quantity in quantities.items():
            row = ctx.db.execute('SELECT stock FROM offers WHERE branch_id=? AND product_id=?', (branch['id'], product_id)).fetchone()
            if row['stock'] is not None:
                cursor = ctx.db.execute('UPDATE offers SET stock=stock-? WHERE branch_id=? AND product_id=? AND stock>=?', (quantity, branch['id'], product_id, quantity))
                if cursor.rowcount != 1:
                    fail(409, 'stock', 'Otro pedido tomó las últimas existencias. Cotiza de nuevo.')
        redeemed = quote.get('redeem_points', 0)
        if redeemed and (not quote_row['user_id'] or self.balance(ctx.db, quote_row['user_id']) < redeemed):
            fail(409, 'points', 'El saldo de puntos cambió. Cotiza de nuevo.')
        order_id, order_token = uid('ord_'), secrets.token_urlsafe(32)
        sequence = ctx.db.execute('SELECT COUNT(*) AS n FROM orders').fetchone()['n'] + 1
        number = 'QH-' + datetime.now(timezone.utc).strftime('%y%m%d') + '-' + str(sequence).zfill(5)
        timestamp = now()
        fields = {'id': order_id, 'number': number, 'token': order_token, 'user_id': quote_row['user_id'], 'owner': ctx.owner,
            'branch_id': branch['id'], 'modality': quote['modality'], 'status': 'pending', 'payment_status': 'pending',
            'payment_method': payment_method, 'total_cents': quote['total_cents'], 'redeemed_points': redeemed,
            'reservation_expires_at': time.time() + 1800, 'slot_id': quote['slot_id'], 'snapshot': dumps(quote),
            'customer': dumps(customer), 'notes': notes, 'created_at': timestamp, 'updated_at': timestamp,
            'idempotency_scope': ctx.owner, 'idempotency_key': key, 'payload_hash': digest}
        ctx.db.execute('INSERT INTO orders(' + ','.join(fields) + ') VALUES(' + ','.join('?' for _ in fields) + ')', tuple(fields.values()))
        ctx.db.execute('UPDATE quotes SET used_order_id=? WHERE id=?', (order_id, quote['id']))
        order = ctx.db.execute('SELECT * FROM orders WHERE id=?', (order_id,)).fetchone()
        self.ledger(ctx.db, order, -redeemed, 'redeem', 'redeem:' + order_id)
        if redeemed:
            self.event(ctx.db, 'reward_redeemed', order, 'redeem:' + order_id, {'points': redeemed})
        ctx.db.execute('INSERT INTO timeline(order_id,status,at,note) VALUES(?,?,?,?)', (order_id, 'pending', timestamp, 'Pedido recibido; pendiente de aceptación.'))
        self.audit(ctx, 'order.created', order_id, branch['id'], {'privacy_consent': True, 'privacy_version': '2026-12-08', 'payment_method': payment_method})
        self.event(ctx.db, 'order_created', order, 'created:' + order_id)
        return Response(self.order_created(ctx.db, order), 201)

    def order_by_token(self, db, token):
        token = text(token, 'order_token', 100, True)
        order = db.execute('SELECT * FROM orders WHERE token=?', (token,)).fetchone()
        if not order:
            fail(404, 'order', 'Pedido no encontrado.')
        return order

    def order_json(self, order, full=False, role=None):
        snapshot = loads(order['snapshot'])
        result = {key: order[key] for key in ('id', 'number', 'token', 'branch_id', 'modality', 'status', 'payment_status', 'payment_method',
                  'total_cents', 'paid_cents', 'refunded_cents', 'slot_id', 'created_at', 'updated_at', 'driver_id')}
        result.update({key: snapshot.get(key, 0) for key in ('subtotal_cents', 'packaging_cents', 'delivery_cents', 'discount_cents')})
        result.update({'items': snapshot['items'], 'currency': 'mxn', 'loyalty_earned': order['earned_points'] - order['reversed_points'],
            'redeemed_points': order['redeemed_points'], 'refundable_cents': max(0, order['paid_cents'] - order['refunded_cents']),
            'remaining_cents': max(0, order['total_cents'] - order['paid_cents']), 'mode': self.mode,
            'reservation_expires_at': iso(order['reservation_expires_at']) if order['reservation_expires_at'] else None})
        if full:
            customer = loads(order['customer'])
            result['notes'] = order['notes']
            if role in ('owner', 'manager'):
                result['customer'], result['address'] = customer, snapshot.get('address')
                result['user_id'] = order['user_id']
            elif role == 'driver':
                result['customer'] = {'name': customer['name'], 'phone': customer['phone']}
                result['address'] = snapshot.get('address')
            else:
                result['customer'] = {'name': customer['name'].split()[0]}
                # Kitchen sees preparation notes, never delivery address/contact or a public capability token.
                result.pop('token', None)
        return result

    def public_order(self, db, order):
        timeline = [dict(row) for row in db.execute('SELECT status,at,note FROM timeline WHERE order_id=? ORDER BY id', (order['id'],))]
        return {'order': self.order_json(order), 'timeline': timeline, 'loyalty_earned': order['earned_points'] - order['reversed_points']}

    def order_created(self, db, order):
        branch = self.branch(db, order['branch_id'])
        tracking_url = '/pedido/?token=' + order['token']
        whatsapp, demo_message = None, None
        if self.demo and branch.get('demo_scenario_enabled') is True:
            demo_message = ('DEMOSTRACIÓN · PEDIDO FICTICIO. NO ENVIAR, NO PREPARAR NI COBRAR.\n'
                + f"Sucursal: {branch['name']}\nFolio: {order['number']}\nTotal: MXN ${order['total_cents']/100:.2f}\n"
                + 'Seguimiento de prueba: ' + self.base_url + tracking_url)
        elif branch.get('whatsapp'):
            template = (self.brand.get('contact') or {}).get('order_greeting') or 'Hola {name}, mi pedido es {number}.'
            try:
                greeting = template.format(name=self.brand.get('name') or 'el negocio', number=order['number'])
            except (KeyError, IndexError, ValueError):
                greeting = f"Hola {self.brand.get('name') or 'el negocio'}, mi pedido es {order['number']}."
            message = greeting + f" Total MXN ${order['total_cents']/100:.2f}. " + self.base_url + tracking_url
            if self.demo:
                message = 'DEMOSTRACIÓN · PEDIDO DE PRUEBA. NO PREPARAR NI COBRAR. ' + message
            whatsapp = 'https://wa.me/' + branch['whatsapp'].lstrip('+') + '?' + urlencode({'text': message})
        return {'order': self.order_json(order), 'tracking_url': tracking_url, 'whatsapp_url': whatsapp,
                'whatsapp_demo_message': demo_message,
                'payment_url': '/pago-demo/?token=' + order['token'] if self.demo and order['payment_method'] == 'stripe' else order['payment_url']}

    def release_stock(self, db, order):
        if order['stock_released'] or order['status'] in COMPLETE:
            return
        snapshot = loads(order['snapshot'])
        for line in snapshot['items']:
            db.execute('UPDATE offers SET stock=stock+? WHERE branch_id=? AND product_id=? AND stock IS NOT NULL', (line['quantity'], order['branch_id'], line['product_id']))
        db.execute('UPDATE orders SET stock_released=1 WHERE id=?', (order['id'],))

    def return_redemption(self, db, order, target):
        difference = target - order['returned_points']
        if difference > 0:
            self.ledger(db, order, difference, 'redemption_return', f"return:{order['id']}:{target}")
            db.execute('UPDATE orders SET returned_points=? WHERE id=?', (target, order['id']))

    def cleanup(self, db):
        expired = db.execute("SELECT * FROM orders WHERE status='pending' AND paid_cents=0 AND reservation_expires_at<?", (time.time(),)).fetchall()
        for order in expired:
            self.release_stock(db, order)
            self.return_redemption(db, order, order['redeemed_points'])
            db.execute("UPDATE orders SET status='expired',payment_status='expired',updated_at=? WHERE id=?", (now(), order['id']))
            db.execute('INSERT INTO timeline(order_id,status,at,note) VALUES(?,?,?,?)', (order['id'], 'expired', now(), 'Venció la reserva sin pago o aceptación.'))
        db.execute('DELETE FROM sessions WHERE expires_at<?', (time.time(),))
        db.execute('DELETE FROM attempts WHERE started<?', (time.time() - 86400,))
        db.execute('DELETE FROM quotes WHERE expires_at<? AND used_order_id IS NULL', (time.time() - 86400,))

    def checkout(self, ctx, order):
        if order['owner'] != ctx.owner:
            fail(403, 'order_owner', 'Esta sesión no creó el pedido.')
        if order['payment_method'] != 'stripe' or order['status'] in ('cancelled', 'expired') or order['paid_cents'] >= order['total_cents']:
            fail(409, 'checkout_state', 'El estado del pedido no admite un nuevo pago.')
        if self.demo:
            return {'url': '/pago-demo/?token=' + order['token'], 'provider': 'local', 'mode': 'demo'}
        if not self.operator_matches(self.branch(ctx.db, order['branch_id'])):
            fail(409, 'operator_unverified', 'La entidad receptora de esta sucursal no coincide con la cuenta de pago autorizada.')
        if order['payment_url']:
            return {'url': order['payment_url'], 'provider': 'stripe', 'mode': self.stripe.mode}
        checkout = self.stripe.checkout(order, self.brand.get('name') or 'Pedido')
        if not checkout.get('id') or not str(checkout.get('url', '')).startswith('https://checkout.stripe.com/'):
            fail(502, 'provider_response', 'Respuesta inválida de la pasarela.')
        ctx.db.execute('UPDATE orders SET stripe_checkout_id=?,payment_url=?,updated_at=? WHERE id=?', (checkout['id'], checkout['url'], now(), order['id']))
        return {'url': checkout['url'], 'provider': 'stripe', 'mode': self.stripe.mode}

    def confirm_payment(self, db, order, amount, method, key):
        payload_hash = hashlib.sha256(dumps({'amount': amount, 'method': method}).encode()).hexdigest()
        previous = db.execute('SELECT * FROM payments WHERE order_id=? AND idempotency_key=?', (order['id'], key)).fetchone()
        if previous:
            if previous['payload_hash'] != payload_hash:
                fail(409, 'payment_idempotency', 'El pago repetido tiene otro importe.')
            return
        amount = integer(amount, 'amount_cents', 1)
        if order['paid_cents'] + amount > order['total_cents']:
            fail(409, 'payment_amount', 'El pago supera el saldo del pedido.')
        db.execute('INSERT INTO payments VALUES(?,?,?,?,?,?,?)', (uid('pay_'), order['id'], amount, method, key, payload_hash, now()))
        paid = order['paid_cents'] + amount
        status = 'paid' if paid == order['total_cents'] else 'partial'
        if order['status'] in ('cancelled', 'expired'):
            status = 'paid_review'
        db.execute('UPDATE orders SET paid_cents=?,payment_status=?,reservation_expires_at=NULL,updated_at=? WHERE id=?', (paid, status, now(), order['id']))
        db.execute('INSERT INTO timeline(order_id,status,at,note) VALUES(?,?,?,?)',
            (order['id'], status, now(), 'Pago confirmado.' if status != 'paid_review' else 'Pago recibido fuera de la reserva; requiere resolución y posible reembolso.'))
        updated = db.execute('SELECT * FROM orders WHERE id=?', (order['id'],)).fetchone()
        self.event(db, 'payment_confirmed', updated, 'payment:' + method + ':' + key, {'amount_cents': amount, 'currency': 'mxn'})
        if paid == order['total_cents']:
            self.event(db, 'purchase', updated, 'purchase:' + order['id'], {'amount_cents': paid, 'currency': 'mxn'})
        self.accrue(db, updated)

    def accrue(self, db, order):
        if not order['user_id'] or order['status'] not in COMPLETE or order['paid_cents'] != order['total_cents']:
            return
        existing = db.execute('SELECT 1 FROM ledger WHERE event_key=?', ('earn:' + order['id'],)).fetchone()
        if existing:
            return
        snapshot = loads(order['snapshot'])
        rules = self.loyalty(db)
        if not self.demo and not rules.get('approved'):
            return
        points = max(0, snapshot['subtotal_cents'] - snapshot['discount_cents']) // rules['earn_every_cents']
        # Record the original award and cumulative proportional reversal separately, even if refund arrived first.
        self.ledger(db, order, points, 'earn', 'earn:' + order['id'])
        db.execute('UPDATE orders SET earned_points=? WHERE id=?', (points, order['id']))
        if points:
            self.event(db, 'points_earned', order, 'points:' + order['id'], {'points': points})
        self.reconcile_points(db, db.execute('SELECT * FROM orders WHERE id=?', (order['id'],)).fetchone())

    def reconcile_points(self, db, order):
        target = order['earned_points'] * order['refunded_cents'] // order['total_cents'] if order['total_cents'] else 0
        difference = target - order['reversed_points']
        if difference > 0:
            self.ledger(db, order, -difference, 'earn_refund_reverse', f"earn-reverse:{order['id']}:{target}")
            db.execute('UPDATE orders SET reversed_points=? WHERE id=?', (target, order['id']))
        returned = order['redeemed_points'] * order['refunded_cents'] // order['total_cents'] if order['total_cents'] else 0
        self.return_redemption(db, order, returned)

    def club(self, ctx):
        self.require(ctx, {'customer'})
        orders = [self.order_json(row) for row in ctx.db.execute('SELECT * FROM orders WHERE user_id=? ORDER BY created_at DESC LIMIT 100', (ctx.user['id'],))]
        ledger = [dict(row) for row in ctx.db.execute('SELECT id,branch_id,order_id,points,kind,created_at FROM ledger WHERE user_id=? ORDER BY rowid DESC LIMIT 200', (ctx.user['id'],))]
        return {'customer': self.user_json(ctx.user), 'balance': self.balance(ctx.db, ctx.user['id']), 'ledger': ledger,
                'rewards': self.loyalty(ctx.db).get('rewards', []), 'orders': orders,
                'consents': {'privacy': True, 'marketing': bool(ctx.user['marketing_consent'])}, 'mode': self.mode}

    def survey(self, ctx, body):
        order = self.order_by_token(ctx.db, body.get('order_token', ''))
        if order['status'] not in COMPLETE:
            fail(409, 'survey_state', 'La encuesta está disponible al completar el pedido.')
        nps, csat = integer(body.get('nps'), 'nps', 0, 10), integer(body.get('csat'), 'csat', 1, 5)
        comment = text(body.get('comment', ''), 'comment', 2000)
        if ctx.db.execute('SELECT 1 FROM surveys WHERE order_id=?', (order['id'],)).fetchone():
            fail(409, 'survey_exists', 'Este pedido ya tiene una encuesta.')
        survey_id = uid('sur_')
        ctx.db.execute('INSERT INTO surveys VALUES(?,?,?,?,?,?,?)', (survey_id, order['id'], order['branch_id'], nps, csat, comment, now()))
        self.event(ctx.db, 'survey_answered', order, 'survey:' + order['id'])
        return Response({'id': survey_id, 'message': 'Gracias por compartir tu experiencia.'}, 201)

    def webhook(self, db, raw, signature):
        verify_stripe_signature(raw, signature, self.stripe.webhook_secret)
        try:
            event = json.loads(raw)
        except (ValueError, UnicodeDecodeError):
            fail(400, 'webhook_json', 'Evento inválido.')
        if not isinstance(event, dict):
            fail(400, 'webhook_json', 'Evento inválido.')
        event_id = text(event.get('id', ''), 'event.id', 255, True)
        event_type = text(event.get('type', ''), 'event.type', 120, True)
        digest = hashlib.sha256(raw).hexdigest()
        previous = db.execute('SELECT * FROM webhook_events WHERE id=?', (event_id,)).fetchone()
        if previous:
            if previous['payload_hash'] != digest:
                fail(409, 'webhook_conflict', 'Evento repetido con otro contenido.')
            return {'received': True, 'duplicate': True}
        if event.get('account', '') != self.stripe.account:
            fail(400, 'stripe_account', 'Cuenta Stripe no coincide.')
        if event.get('livemode') is not False and not (self.stripe.allow_live and event.get('livemode') is True):
            fail(400, 'stripe_mode', 'Modo Stripe no autorizado.')
        event_data = event.get('data')
        if not isinstance(event_data, dict):
            fail(400, 'webhook_object', 'Datos Stripe inválidos.')
        obj = event_data.get('object', {})
        if not isinstance(obj, dict):
            fail(400, 'webhook_object', 'Objeto Stripe inválido.')
        handled = False
        if event_type in ('checkout.session.completed', 'checkout.session.async_payment_succeeded'):
            metadata = obj.get('metadata')
            if not isinstance(metadata, dict):
                fail(400, 'stripe_order', 'Metadata Stripe inválida.')
            order_id = text(metadata.get('order_id', ''), 'order_id', 100, True)
            order = db.execute('SELECT * FROM orders WHERE id=?', (order_id,)).fetchone()
            if not order or order['payment_method'] != 'stripe' or not order['stripe_checkout_id'] or order['stripe_checkout_id'] != obj.get('id'):
                fail(400, 'stripe_order', 'Checkout no asociado al pedido.')
            if obj.get('client_reference_id') != order['id'] or obj.get('amount_total') != order['total_cents'] or obj.get('currency') != 'mxn':
                fail(400, 'stripe_amount', 'Referencia, importe o moneda no coincide.')
            if obj.get('payment_status') == 'paid':
                intent = obj.get('payment_intent')
                if not isinstance(intent, str) or not intent.startswith('pi_'):
                    fail(400, 'stripe_reference', 'Falta referencia del pago.')
                db.execute('UPDATE orders SET stripe_payment_intent=? WHERE id=?', (intent, order['id']))
                self.confirm_payment(db, order, order['total_cents'], 'stripe', 'stripe:' + obj['id'])
                handled = True
        elif event_type in ('refund.updated', 'refund.created', 'charge.refund.updated'):
            self.handle_refund_event(db, obj)
            handled = True
        elif event_type == 'charge.refunded':
            refund_data = obj.get('refunds')
            if not isinstance(refund_data, dict) or not isinstance(refund_data.get('data'), list):
                fail(400, 'refund_object', 'Lista de reembolsos inválida.')
            for refund in refund_data['data']:
                if not isinstance(refund, dict):
                    fail(400, 'refund_object', 'Reembolso inválido.')
                refund = dict(refund)
                refund.setdefault('payment_intent', obj.get('payment_intent'))
                self.handle_refund_event(db, refund)
            handled = True
        db.execute('INSERT INTO webhook_events VALUES(?,?,?,?)', (event_id, event_type, digest, now()))
        return {'received': True, 'handled': handled}

    def handle_refund_event(self, db, obj):
        provider_id = text(obj.get('id', ''), 'refund.id', 255, True)
        order = db.execute('SELECT * FROM orders WHERE stripe_payment_intent=?', (obj.get('payment_intent'),)).fetchone()
        if not order:
            fail(400, 'refund_order', 'Reembolso no asociado a un pago conciliado.')
        amount = integer(obj.get('amount'), 'refund.amount', 1)
        if obj.get('currency') != 'mxn':
            fail(400, 'refund_currency', 'Moneda de reembolso no coincide.')
        metadata = obj.get('metadata') or {}
        if not isinstance(metadata, dict):
            fail(400, 'refund_object', 'Metadata de reembolso inválida.')
        refund = db.execute('SELECT * FROM refunds WHERE provider_id=? OR id=?', (provider_id, metadata.get('refund_id', ''))).fetchone()
        if refund:
            if refund['order_id'] != order['id'] or refund['amount_cents'] != amount or (refund['provider_id'] and refund['provider_id'] != provider_id):
                fail(400, 'refund_mismatch', 'Reembolso no coincide con la solicitud.')
        else:
            if amount > order['paid_cents'] - order['refunded_cents']:
                fail(400, 'refund_amount', 'Reembolso supera el saldo conciliado.')
            refund_id = uid('ref_')
            db.execute('INSERT INTO refunds VALUES(?,?,?,?,?,?,?,?,?,?)',
                (refund_id, order['id'], amount, 'pending', 'Reembolso confirmado desde Stripe', 'external:' + provider_id,
                 hashlib.sha256(provider_id.encode()).hexdigest(), provider_id, now(), now()))
            refund = db.execute('SELECT * FROM refunds WHERE id=?', (refund_id,)).fetchone()
        db.execute('UPDATE refunds SET provider_id=?,updated_at=? WHERE id=?', (provider_id, now(), refund['id']))
        if obj.get('status') == 'succeeded':
            self.confirm_refund(db, refund)
        elif obj.get('status') in ('failed', 'canceled') and refund['status'] != 'succeeded':
            db.execute("UPDATE refunds SET status='failed',updated_at=? WHERE id=?", (now(), refund['id']))

    def confirm_refund(self, db, refund):
        current = db.execute('SELECT * FROM refunds WHERE id=?', (refund['id'],)).fetchone()
        if current['status'] == 'succeeded':
            return
        order = db.execute('SELECT * FROM orders WHERE id=?', (refund['order_id'],)).fetchone()
        new_total = order['refunded_cents'] + refund['amount_cents']
        if new_total > order['paid_cents']:
            fail(409, 'refund_amount', 'El reembolso supera los pagos conciliados.')
        db.execute("UPDATE refunds SET status='succeeded',updated_at=? WHERE id=?", (now(), refund['id']))
        status = 'refunded' if new_total == order['paid_cents'] else 'partially_refunded'
        db.execute('UPDATE orders SET refunded_cents=?,payment_status=?,updated_at=? WHERE id=?', (new_total, status, now(), order['id']))
        updated = db.execute('SELECT * FROM orders WHERE id=?', (order['id'],)).fetchone()
        self.reconcile_points(db, updated)
        self.event(db, 'refund_confirmed', updated, 'refund:' + refund['id'], {'amount_cents': refund['amount_cents'], 'currency': 'mxn'})
        db.execute('INSERT INTO timeline(order_id,status,at,note) VALUES(?,?,?,?)', (order['id'], status, now(), 'Reembolso confirmado.'))

    def scoped_order(self, ctx, order_id, roles=None):
        self.require(ctx, roles or {'owner', 'manager', 'kitchen', 'driver'})
        order = ctx.db.execute('SELECT * FROM orders WHERE id=?', (order_id,)).fetchone()
        if not order:
            fail(404, 'order', 'Pedido no encontrado.')
        self.require(ctx, roles or {'owner', 'manager', 'kitchen', 'driver'}, order['branch_id'])
        if ctx.user['role'] == 'driver' and order['driver_id'] != ctx.user['id']:
            fail(403, 'driver_assignment', 'Solo puedes consultar entregas asignadas a ti.')
        return order

    def admin(self, ctx, method, path, q, body):
        if path == '/admin/funnels' and method == 'GET':
            self.require(ctx, {'owner'})
            return {'events': [dict(r) for r in ctx.db.execute('SELECT name,branch_id,channel,COUNT(*) AS count FROM events GROUP BY name,branch_id,channel ORDER BY name')],
                'licenses': [dict(r) for r in ctx.db.execute('SELECT status,COUNT(*) AS count FROM license_leads GROUP BY status')],
                'mode': self.mode, 'note': 'Conteos locales; no visitantes únicos ni atribución de ventas externas.'}
        if path == '/admin/branches' and method == 'GET':
            branches = self.permitted_branches(ctx, roles=STAFF)
            return {'items': [self.branch(ctx.db, branch) for branch in branches]}
        if path == '/admin/branches' and method == 'POST':
            return self.create_branch(ctx, body)
        if path == '/admin/categories' and method == 'POST':
            return self.create_category(ctx, body)
        if path == '/admin/catalog/import' and method == 'POST':
            return self.import_catalog(ctx, body)
        if path == '/admin/authorizations' and method == 'GET':
            return self.list_authorizations(ctx)
        if path == '/admin/authorizations' and method == 'POST':
            return self.grant_authorization(ctx, body)
        if path == '/admin/drivers' and method == 'GET':
            branches = self.permitted_branches(ctx, q.get('branch_id'))
            return {'items': [{'id': r['id'], 'name': r['name'], 'branch_ids': loads(r['branch_ids'])} for r in ctx.db.execute("SELECT * FROM users WHERE role='driver' AND active=1") if set(loads(r['branch_ids'])) & set(branches)]}
        if path == '/admin/dashboard' and method == 'GET':
            return self.dashboard(ctx, q)
        if path == '/admin/orders' and method == 'GET':
            branches = self.permitted_branches(ctx, q.get('branch_id'), {'owner', 'manager', 'kitchen', 'driver'})
            orders = self.filtered_orders(ctx.db, branches, q)
            if ctx.user['role'] == 'driver':
                orders = [o for o in orders if o['driver_id'] == ctx.user['id']]
            return {'items': [self.order_json(order, True, ctx.user['role']) for order in orders[:500]]}
        match = re.fullmatch(r'/admin/orders/([A-Za-z0-9_-]+)(/(status|payment|refund|assign))?', path)
        if match:
            order = self.scoped_order(ctx, match[1])
            if method == 'GET' and not match[2]:
                return {'order': self.order_json(order, True, ctx.user['role']),
                        'timeline': [dict(r) for r in ctx.db.execute('SELECT status,at,note FROM timeline WHERE order_id=? ORDER BY id', (order['id'],))],
                        'refunds': [dict(r) for r in ctx.db.execute('SELECT * FROM refunds WHERE order_id=? ORDER BY created_at DESC', (order['id'],))] if ctx.user['role'] in ('owner','manager') else [],
                        'refund_pending_cents': ctx.db.execute("SELECT COALESCE(SUM(amount_cents),0) AS n FROM refunds WHERE order_id=? AND status='pending'", (order['id'],)).fetchone()['n']}
            if method == 'POST' and match[3] == 'status':
                return self.order_status(ctx, order, body)
            if method == 'POST' and match[3] == 'payment':
                self.require(ctx, {'owner', 'manager'}, order['branch_id'])
                if body.get('method') != 'cash' or order['payment_method'] == 'stripe' or order['status'] in ('cancelled', 'expired'):
                    fail(409, 'cash_payment', 'Este pedido no admite cobro manual en efectivo.')
                amount = integer(body.get('amount_cents'), 'amount_cents', 1)
                key = text(body.get('idempotency_key', ''), 'idempotency_key', 120, True)
                self.confirm_payment(ctx.db, order, amount, 'cash', key)
                self.audit(ctx, 'payment.cash', order['id'], order['branch_id'], {'amount_cents': amount})
                return {'order': self.order_json(ctx.db.execute('SELECT * FROM orders WHERE id=?', (order['id'],)).fetchone(), True, ctx.user['role'])}
            if method == 'POST' and match[3] == 'refund':
                return self.request_refund(ctx, order, body)
            if method == 'POST' and match[3] == 'assign':
                self.require(ctx, {'owner', 'manager'}, order['branch_id'])
                driver_id = body.get('driver_id')
                driver = ctx.db.execute("SELECT * FROM users WHERE id=? AND role='driver' AND active=1", (driver_id,)).fetchone()
                if order['modality'] != 'delivery' or not driver or order['branch_id'] not in loads(driver['branch_ids']):
                    fail(400, 'driver', 'Repartidor no válido para este pedido.')
                ctx.db.execute('UPDATE orders SET driver_id=?,updated_at=? WHERE id=?', (driver_id, now(), order['id']))
                self.audit(ctx, 'order.assign', order['id'], order['branch_id'], {'driver_id': driver_id})
                return {'order': self.order_json(ctx.db.execute('SELECT * FROM orders WHERE id=?', (order['id'],)).fetchone(), True, ctx.user['role'])}
        if path == '/admin/catalog' and method == 'GET':
            branch_id = q.get('branch_id', self.default_branch)
            self.require(ctx, {'owner', 'manager', 'kitchen'}, branch_id)
            return self.catalog(ctx.db, branch_id, True)
        match = re.fullmatch(r'/admin/offers/([^/]+)/([^/]+)', path)
        if match and method == 'PATCH':
            return self.edit_offer(ctx, match[1], match[2], body)
        match = re.fullmatch(r'/admin/branches/([^/]+)', path)
        if match and method == 'PATCH':
            return self.edit_branch(ctx, match[1], body)
        match = re.fullmatch(r'/admin/products(?:/([^/]+))?', path)
        if match and method in ('POST', 'PATCH'):
            return self.edit_product(ctx, match[1], body, method)
        if path in ('/admin/customers', '/admin/loyalty', '/admin/surveys', '/admin/audit') and method == 'GET':
            return self.admin_lists(ctx, path, q)
        if path == '/admin/export' and method == 'GET':
            return self.export(ctx, q)
        match = re.fullmatch(r'/admin/users(?:/([^/]+))?', path)
        if match:
            return self.admin_users(ctx, method, match[1], body)
        fail(404, 'not_found', 'Ruta de administración no encontrada.')

    def order_status(self, ctx, order, body):
        target = body.get('status')
        transition = {'pending': {'accepted', 'cancelled'}, 'accepted': {'preparing', 'cancelled'},
            'preparing': {'ready', 'cancelled'}, 'ready': {'out_for_delivery' if order['modality'] == 'delivery' else 'collected', 'cancelled'},
            'out_for_delivery': {'delivered', 'cancelled'}}
        if target == order['status']:
            return {'order': self.order_json(order, True, ctx.user['role'])}
        if target not in transition.get(order['status'], set()):
            fail(409, 'order_transition', 'Transición no permitida para el estado y modalidad actuales.')
        role = ctx.user['role']
        if role == 'kitchen' and target not in {'preparing', 'ready'}:
            fail(403, 'role', 'Cocina solo puede iniciar preparación y marcar listo.')
        if role == 'driver' and target not in {'out_for_delivery', 'delivered'}:
            fail(403, 'role', 'Reparto solo puede iniciar y completar su entrega.')
        if order['payment_method'] == 'stripe' and target not in ('cancelled',) and order['paid_cents'] < order['total_cents']:
            fail(409, 'payment_required', 'El pago en línea debe confirmarse antes de aceptar el pedido.')
        if target == 'out_for_delivery' and not order['driver_id']:
            fail(409, 'driver_required', 'Asigna repartidor antes de iniciar entrega.')
        reason = text(body.get('reason', ''), 'reason', 500)
        if target == 'cancelled':
            if not reason:
                fail(400, 'reason', 'Indica el motivo de cancelación.')
            self.release_stock(ctx.db, order)
            if order['paid_cents'] == 0:
                self.return_redemption(ctx.db, order, order['redeemed_points'])
        ctx.db.execute('UPDATE orders SET status=?,reservation_expires_at=NULL,updated_at=? WHERE id=?', (target, now(), order['id']))
        # Private cancellation reasons stay in audit; public timeline contains no customer data.
        ctx.db.execute('INSERT INTO timeline(order_id,status,at,note) VALUES(?,?,?,?)', (order['id'], target, now(), 'Estado actualizado por la sucursal.'))
        self.audit(ctx, 'order.status', order['id'], order['branch_id'], {'from': order['status'], 'to': target, 'reason': reason})
        updated = ctx.db.execute('SELECT * FROM orders WHERE id=?', (order['id'],)).fetchone()
        if target in ('accepted', 'delivered', 'collected'):
            self.event(ctx.db, 'order_' + target, updated, target + ':' + order['id'])
        self.accrue(ctx.db, updated)
        return {'order': self.order_json(ctx.db.execute('SELECT * FROM orders WHERE id=?', (order['id'],)).fetchone(), True, role)}

    def request_refund(self, ctx, order, body):
        self.require(ctx, {'owner', 'manager'}, order['branch_id'])
        amount = integer(body.get('amount_cents'), 'amount_cents', 1)
        reason = text(body.get('reason', ''), 'reason', 500, True)
        key = text(body.get('idempotency_key', ''), 'idempotency_key', 120, True)
        digest = hashlib.sha256(dumps({'amount_cents': amount, 'reason': reason}).encode()).hexdigest()
        refund = ctx.db.execute('SELECT * FROM refunds WHERE order_id=? AND idempotency_key=?', (order['id'], key)).fetchone()
        if refund:
            if refund['payload_hash'] != digest:
                fail(409, 'refund_idempotency', 'Clave de reembolso usada con otros datos.')
            if refund['status'] != 'pending' or refund['provider_id']:
                return {'refund': dict(refund), 'order': self.order_json(order, True, ctx.user['role'])}
        else:
            pending = ctx.db.execute("SELECT COALESCE(SUM(amount_cents),0) AS total FROM refunds WHERE order_id=? AND status='pending'", (order['id'],)).fetchone()['total']
            if amount > order['paid_cents'] - order['refunded_cents'] - pending:
                fail(409, 'refund_amount', 'El importe supera el saldo disponible para reembolso.')
            refund_id = 'ref_' + hashlib.sha256((order['id'] + ':' + key).encode()).hexdigest()[:24]
            ctx.db.execute('INSERT INTO refunds VALUES(?,?,?,?,?,?,?,?,?,?)', (refund_id, order['id'], amount, 'pending', reason, key, digest, None, now(), now()))
            refund = ctx.db.execute('SELECT * FROM refunds WHERE id=?', (refund_id,)).fetchone()
            self.audit(ctx, 'refund.requested', order['id'], order['branch_id'], {'refund_id': refund_id, 'amount_cents': amount, 'reason': reason})
        if self.demo or order['payment_method'] != 'stripe':
            self.confirm_refund(ctx.db, refund)
        else:
            try:
                provider = self.stripe.refund(order, refund)
                if provider.get('amount') != amount or provider.get('currency') != 'mxn' or provider.get('payment_intent') != order['stripe_payment_intent'] or not str(provider.get('id', '')).startswith('re_'):
                    fail(502, 'provider_response', 'Respuesta de reembolso no coincide; pendiente de conciliar.')
                ctx.db.execute('UPDATE refunds SET provider_id=?,updated_at=? WHERE id=?', (provider['id'], now(), refund['id']))
                if provider.get('status') == 'succeeded':
                    self.confirm_refund(ctx.db, refund)
                elif provider.get('status') in ('failed', 'canceled'):
                    ctx.db.execute("UPDATE refunds SET status='failed',updated_at=? WHERE id=?", (now(), refund['id']))
            except APIError:
                # Keep the intent and its provider idempotency key on uncertainty; never fake success.
                return Response({'refund': dict(ctx.db.execute('SELECT * FROM refunds WHERE id=?', (refund['id'],)).fetchone()),
                    'order': self.order_json(order, True, ctx.user['role']), 'warning': 'Reembolso pendiente de conciliación. Reintenta con la misma clave.'}, 202)
        return {'refund': dict(ctx.db.execute('SELECT * FROM refunds WHERE id=?', (refund['id'],)).fetchone()),
                'order': self.order_json(ctx.db.execute('SELECT * FROM orders WHERE id=?', (order['id'],)).fetchone(), True, ctx.user['role'])}

    def date_bounds(self, q, timezone_name='UTC'):
        bounds = []
        for key in ('from', 'to'):
            value = q.get(key)
            if not value:
                bounds.append(None)
                continue
            try:
                if re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
                    parsed = datetime.fromisoformat(value).replace(tzinfo=ZoneInfo(timezone_name))
                    if key == 'to':
                        parsed += timedelta(days=1)
                else:
                    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
                    if parsed.tzinfo is None:
                        raise ValueError()
                bounds.append(parsed.astimezone(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z'))
            except (ValueError, TypeError):
                fail(400, 'date', 'Fecha inválida. Usa YYYY-MM-DD o ISO con zona horaria.')
        if bounds[0] and bounds[1] and bounds[0] >= bounds[1]:
            fail(400, 'date', 'El inicio debe preceder al final.')
        return bounds

    def filtered_orders(self, db, branches, q):
        if not branches:
            return []
        sql = 'SELECT * FROM orders WHERE branch_id IN (' + ','.join('?' for _ in branches) + ')'
        args = list(branches)
        if q.get('status'):
            sql += ' AND status=?'
            args.append(q['status'])
        start, end = self.date_bounds(q, self.branch(db, branches[0]).get('timezone', 'UTC') if len(branches) == 1 else 'UTC')
        if start:
            sql += ' AND created_at>=?'
            args.append(start)
        if end:
            sql += ' AND created_at<?'
            args.append(end)
        return list(db.execute(sql + ' ORDER BY created_at DESC', args))

    def survey_rows(self, db, branches, q):
        if not branches:
            return []
        sql = 'SELECT * FROM surveys WHERE branch_id IN (' + ','.join('?' for _ in branches) + ')'
        args = list(branches)
        start, end = self.date_bounds(q, self.branch(db, branches[0]).get('timezone', 'UTC') if len(branches) == 1 else 'UTC')
        if start:
            sql += ' AND created_at>=?'
            args.append(start)
        if end:
            sql += ' AND created_at<?'
            args.append(end)
        return list(db.execute(sql + ' ORDER BY created_at DESC', args))

    def survey_kpis(self, rows):
        total = len(rows)
        promoters = sum(r['nps'] >= 9 for r in rows)
        detractors = sum(r['nps'] <= 6 for r in rows)
        satisfied = sum(r['csat'] >= 4 for r in rows)
        return {'nps': round(100 * (promoters - detractors) / total, 2) if total else None,
                'csat': round(100 * satisfied / total, 2) if total else None, 'responses': total,
                'promoters': promoters, 'detractors': detractors, 'satisfied': satisfied}

    def calculate_kpis(self, orders, surveys):
        revenue = sum(o['paid_cents'] for o in orders)
        refunds = sum(o['refunded_cents'] for o in orders)
        net_products, net_packaging, net_delivery, tax, ticket_products = 0, 0, 0, 0, 0
        identities = set()
        paid_orders = 0
        for order in orders:
            snapshot = loads(order['snapshot'])
            retained = max(0, order['paid_cents'] - order['refunded_cents'])
            denominator = max(1, order['total_cents'])
            product_net = snapshot['subtotal_cents'] - snapshot['discount_cents']
            net_products += product_net * retained // denominator
            net_packaging += snapshot.get('packaging_cents', 0) * retained // denominator
            net_delivery += snapshot['delivery_cents'] * retained // denominator
            tax += snapshot.get('product_tax_cents', 0) * retained // denominator
            if order['paid_cents'] == order['total_cents']:
                paid_orders += 1
                ticket_products += (product_net - snapshot.get('product_tax_cents', 0)) * retained // denominator
            customer = loads(order['customer'])
            identity = order['user_id'] or (customer.get('email') or re.sub(r'\D', '', customer['phone']))
            identities.add(hashlib.sha256(identity.encode()).hexdigest())
        return {'orders': len(orders), 'paid_orders': paid_orders, 'accepted_orders': sum(o['status'] not in ('pending', 'expired', 'cancelled') for o in orders),
                'completed_orders': sum(o['status'] in COMPLETE for o in orders), 'revenue_cents': revenue, 'refunds_cents': refunds,
                'net_revenue_cents': net_products - tax, 'net_collected_cents': revenue - refunds,
                'packaging_revenue_cents': net_packaging, 'delivery_revenue_cents': net_delivery,
                'average_ticket_cents': round(ticket_products / paid_orders) if paid_orders else None,
                'customers': len(identities), **self.survey_kpis(surveys),
                'currency': 'mxn', 'period_basis': 'orders.created_at y surveys.created_at; zona declarada en period_timezone',
                'tax_note': 'Simulación sin impuestos configurados' if self.demo else 'Impuestos incluidos según cotización'}

    def dashboard(self, ctx, q):
        branches = self.permitted_branches(ctx, q.get('branch_id'))
        orders = self.filtered_orders(ctx.db, branches, q)
        surveys = self.survey_rows(ctx.db, branches, q)
        by_branch = []
        for branch_id in branches:
            metrics = self.calculate_kpis([o for o in orders if o['branch_id'] == branch_id], [s for s in surveys if s['branch_id'] == branch_id])
            by_branch.append({'branch_id': branch_id, 'name': self.branch(ctx.db, branch_id)['name'], 'kpis': metrics, **metrics})
        return {'kpis': self.calculate_kpis(orders, surveys), 'by_branch': by_branch,
                'recent_orders': [self.order_json(o, True, ctx.user['role']) for o in orders[:15]], 'mode': self.mode,
                'period_timezone': self.branch(ctx.db, branches[0]).get('timezone', 'UTC') if len(branches) == 1 else 'UTC'}

    def edit_offer(self, ctx, branch_id, product_id, body):
        self.require(ctx, {'owner', 'manager'}, branch_id)
        row = ctx.db.execute('SELECT * FROM offers WHERE branch_id=? AND product_id=?', (branch_id, product_id)).fetchone()
        if not row:
            fail(404, 'offer', 'Oferta no encontrada.')
        allowed = {'price_cents', 'available', 'stock', 'price_verified'}
        if set(body) - allowed:
            fail(400, 'offer_fields', 'Campos de oferta inválidos.')
        data = dict(row)
        previous_price, previous_verified = row['price_cents'], row['price_verified']
        if 'price_cents' in body:
            data['price_cents'] = integer(body['price_cents'], 'price_cents', 1, 1000000)
        if 'available' in body:
            data['available'] = int(boolean(body['available'], 'available'))
        if 'stock' in body:
            data['stock'] = None if body['stock'] is None else integer(body['stock'], 'stock', 0, 100000)
        if 'price_verified' in body:
            self.require(ctx, {'owner'})
            data['price_verified'] = int(boolean(body['price_verified'], 'price_verified'))
        elif 'price_cents' in body and not self.demo:
            data['price_verified'] = 0
        ctx.db.execute('UPDATE offers SET price_cents=?,available=?,stock=?,price_verified=?,version=version+1 WHERE branch_id=? AND product_id=?',
            (data['price_cents'], data['available'], data['stock'], data['price_verified'], branch_id, product_id))
        self.audit(ctx, 'offer.update', product_id, branch_id, {'changes': body, 'previous_version': row['version']})
        if data['price_cents'] != previous_price or data['price_verified'] != previous_verified:
            self.record_sensitive(ctx, 'price_change', 'offer:' + branch_id + ':' + product_id, 'Cambio de precio o de vigencia')
        return {'offer': dict(ctx.db.execute('SELECT * FROM offers WHERE branch_id=? AND product_id=?', (branch_id, product_id)).fetchone())}

    def edit_branch(self, ctx, branch_id, body):
        self.require(ctx, {'owner', 'manager'}, branch_id)
        allowed = {'paused', 'ordering_enabled', 'hours', 'delivery_zones', 'name', 'address', 'whatsapp', 'phone', 'maps_url', 'status',
                   'capacity_per_slot', 'verified', 'hours_note', 'tax_rate_bps', 'tax_verified', 'operator_id'}
        if set(body) - allowed:
            fail(400, 'branch_fields', 'Campos de sucursal inválidos.')
        if set(body) & {'verified', 'status', 'tax_verified', 'operator_id'}:
            self.require(ctx, {'owner'})
        branch = self.branch(ctx.db, branch_id)
        if 'operator_id' in body:
            text(body['operator_id'], 'operator_id', 100, True)
        if 'delivery_zones' in body:
            # Managers may edit coverage, but cannot grant or retain approval
            # for a new or changed zone. Unchanged approved zones are preserved.
            if not isinstance(body['delivery_zones'], list):
                fail(400, 'zones', 'Zonas inválidas.')
            previous = {zone['id']: zone for zone in branch.get('delivery_zones', [])}
            for zone in body['delivery_zones']:
                if not isinstance(zone, dict):
                    fail(400, 'zones', 'Zona inválida.')
                if zone.get('verified') is True and ctx.user['role'] != 'owner':
                    old = previous.get(zone.get('id'), {})
                    unchanged = all(zone.get(key) == old.get(key) for key in ('id', 'name', 'postal_codes', 'fee_cents', 'minimum_cents'))
                    if old.get('verified') is not True or not unchanged:
                        fail(403, 'zone_approval', 'El propietario debe aprobar una cobertura nueva o modificada.')
        updated = {**branch, **body}
        if 'tax_rate_bps' in body:
            integer(body['tax_rate_bps'], 'tax_rate_bps', 0, 10000)
            if body['tax_rate_bps'] != branch.get('tax_rate_bps', 0) and 'tax_verified' not in body:
                updated['tax_verified'] = False
        if 'tax_verified' in body:
            boolean(body['tax_verified'], 'tax_verified')
        for key in ('name', 'address', 'phone', 'hours_note'):
            if key in body and body[key] is not None:
                text(body[key], key, 500, key in ('name', 'address'))
        if body.get('maps_url') and not str(body['maps_url']).startswith('https://'):
            fail(400, 'url', 'El mapa debe usar HTTPS.')
        self.validate_branch(updated)
        updated.pop('version', None)
        ctx.db.execute('UPDATE branches SET data=?,version=version+1 WHERE id=?', (dumps(updated), branch_id))
        self.audit(ctx, 'branch.update', branch_id, branch_id, {'changes': body})
        return {'branch': self.branch(ctx.db, branch_id)}

    def edit_product(self, ctx, product_id, body, method):
        self.require(ctx, {'owner'})
        allowed = {'id', 'category_id', 'name', 'name_en', 'description', 'description_en', 'image', 'modifiers', 'tags', 'source_url', 'archived', 'packaging_cents', 'price_cents', 'branch_ids', 'sku', 'slug'}
        if set(body) - allowed:
            fail(400, 'product_fields', 'Campos de producto inválidos.')
        if method == 'POST' and product_id:
            fail(405, 'method', 'Usa POST sobre la colección.')
        old = ctx.db.execute('SELECT * FROM products WHERE id=?', (product_id,)).fetchone() if product_id else None
        if method == 'PATCH' and not old:
            fail(404, 'product', 'Producto no encontrado.')
        product = {**(loads(old['data']) if old else {}), **body}
        product['id'] = product_id or text(body.get('id') or uid('prod_'), 'id', 100, True)
        if not re.fullmatch(r'[A-Za-z0-9_-]+', product['id']):
            fail(400, 'product_id', 'Identificador inválido.')
        if 'branch_ids' in body:
            branch_ids = body['branch_ids']
            known = {row['id'] for row in ctx.db.execute('SELECT id FROM branches')}
            if (not isinstance(branch_ids, list) or not branch_ids or any(not isinstance(item, str) for item in branch_ids)
                    or len(set(branch_ids)) != len(branch_ids) or any(item not in known for item in branch_ids)):
                fail(400, 'branch_ids', 'Sucursales inválidas.')
            product['branch_ids'] = branch_ids
        self.validate_product(product, ctx.db)
        for key in ('name_en', 'description', 'description_en'):
            if key in product:
                text(product[key], key, 3000)
        if product.get('image'):
            self.validate_content_url(ctx, product['image'], require_approved=True)
        archived = int(boolean(body.get('archived', bool(old['archived']) if old else False), 'archived'))
        if old:
            ctx.db.execute('UPDATE products SET data=?,archived=?,version=version+1 WHERE id=?', (dumps(product), archived, product['id']))
            for branch_id in product.get('branch_ids') or []:
                if not ctx.db.execute('SELECT 1 FROM offers WHERE branch_id=? AND product_id=?', (branch_id, product['id'])).fetchone():
                    ctx.db.execute('INSERT INTO offers(branch_id,product_id,price_cents,available,stock,price_verified) VALUES(?,?,?,0,0,0)', (branch_id, product['id'], product.get('price_cents', 0)))
        else:
            ctx.db.execute('INSERT INTO products(id,data,archived) VALUES(?,?,?)', (product['id'], dumps(product), archived))
            targets = product.get('branch_ids') or [row['id'] for row in ctx.db.execute('SELECT id FROM branches')]
            for branch_id in targets:
                ctx.db.execute('INSERT INTO offers(branch_id,product_id,price_cents,available,stock,price_verified) VALUES(?,?,?,0,0,0)', (branch_id, product['id'], product.get('price_cents', 0)))
        self.audit(ctx, 'product.update' if old else 'product.create', product['id'], details={'archived': bool(archived)})
        return {'product': product | {'archived': bool(archived)}}

    def require_authorization(self, ctx, action, destination, authorization_id):
        if action not in SENSITIVE_ACTIONS:
            fail(400, 'authorization_action', 'Acción sensible no reconocida.')
        if not isinstance(authorization_id, str) or not authorization_id:
            fail(403, 'authorization_required', 'Esta acción requiere una autorización registrada para este destino.')
        row = ctx.db.execute('SELECT * FROM authorizations WHERE id=?', (authorization_id,)).fetchone()
        if not row or row['action'] != action or row['destination'] != destination:
            fail(403, 'authorization_required', 'La autorización no corresponde a esta acción y destino.')
        if ctx.db.execute('SELECT 1 FROM authorization_uses WHERE authorization_id=?', (authorization_id,)).fetchone():
            fail(409, 'authorization_used', 'Esa autorización ya se usó.')
        return row

    def record_authorization_use(self, ctx, row, result):
        ctx.db.execute('INSERT INTO authorization_uses(authorization_id,action,destination,actor_id,result,created_at) VALUES(?,?,?,?,?,?)',
            (row['id'], row['action'], row['destination'], ctx.user['id'] if ctx.user else None, result, now()))

    def record_sensitive(self, ctx, action, destination, note):
        """Deja constancia append-only de una acción que ya ejecutó una persona autenticada."""
        granted_by = text(ctx.user['name'] if ctx.user else 'sistema', 'granted_by', 120, True)
        auth_id = uid('auth_')
        ctx.db.execute('INSERT INTO authorizations(id,action,destination,granted_by,actor_id,note,created_at) VALUES(?,?,?,?,?,?,?)',
            (auth_id, action, destination, granted_by, ctx.user['id'] if ctx.user else None, note, now()))
        row = ctx.db.execute('SELECT * FROM authorizations WHERE id=?', (auth_id,)).fetchone()
        self.record_authorization_use(ctx, row, 'recorded')
        return auth_id

    def grant_authorization(self, ctx, body):
        self.require(ctx, {'owner'})
        allowed = {'action', 'destination', 'granted_by', 'note'}
        if set(body) - allowed:
            fail(400, 'authorization_fields', 'Campos de autorización inválidos.')
        action = body.get('action')
        if action not in SENSITIVE_ACTIONS:
            fail(400, 'authorization_action', 'Acción sensible no reconocida.')
        destination = text(body.get('destination', ''), 'destination', 200, True)
        granted_by = text(body.get('granted_by', ''), 'granted_by', 120, True)
        note = text(body.get('note', ''), 'note', 500)
        auth_id = uid('auth_')
        ctx.db.execute('INSERT INTO authorizations(id,action,destination,granted_by,actor_id,note,created_at) VALUES(?,?,?,?,?,?,?)',
            (auth_id, action, destination, granted_by, ctx.user['id'], note, now()))
        row = ctx.db.execute('SELECT * FROM authorizations WHERE id=?', (auth_id,)).fetchone()
        self.audit(ctx, 'authorization.grant', auth_id, details={'action': action, 'destination': destination, 'granted_by': granted_by})
        return Response({'id': row['id'], 'action': row['action'], 'destination': row['destination'], 'granted_by': row['granted_by'], 'created_at': row['created_at']}, 201)

    def list_authorizations(self, ctx):
        self.require(ctx, {'owner'})
        grants = [dict(row) for row in ctx.db.execute('SELECT id,action,destination,granted_by,actor_id,note,created_at FROM authorizations ORDER BY created_at,id')]
        uses = [dict(row) for row in ctx.db.execute('SELECT id,authorization_id,action,destination,actor_id,result,created_at FROM authorization_uses ORDER BY id')]
        return {'grants': grants, 'uses': uses}

    def create_branch(self, ctx, body):
        self.require(ctx, {'owner'})
        allowed = {'id', 'name', 'city', 'address', 'timezone', 'status', 'hours', 'whatsapp', 'phone', 'delivery_zones',
                   'operator_id', 'tax_rate_bps', 'packaging_flat_cents', 'capacity_per_slot', 'capacity_is_assumption',
                   'maps_url', 'website', 'source_id', 'ordering_enabled'}
        if set(body) - allowed:
            fail(400, 'branch_fields', 'Campos de sucursal inválidos.')
        branch_id = text(body.get('id', ''), 'id', 60, True)
        if not re.fullmatch(r'[a-z0-9-]{1,60}', branch_id):
            fail(400, 'branch_id', 'Identificador de sucursal inválido.')
        if ctx.db.execute('SELECT 1 FROM branches WHERE id=?', (branch_id,)).fetchone():
            fail(409, 'branch_exists', 'La sucursal ya existe.')
        branch = {
            'id': branch_id,
            'name': text(body.get('name', ''), 'name', 160, True),
            'city': text(body.get('city', ''), 'city', 120),
            'address': text(body.get('address', ''), 'address', 300),
            'timezone': body.get('timezone') or self.brand.get('timezone') or 'America/Cancun',
            'status': body.get('status', 'unverified'),
            'verified': False,
            'ordering_enabled': boolean(body.get('ordering_enabled', False), 'ordering_enabled'),
            'paused': False,
            'hours': body.get('hours') or {},
            'whatsapp': body.get('whatsapp'),
            'phone': body.get('phone'),
            'delivery_zones': body.get('delivery_zones') or [],
            'operator_id': text(body.get('operator_id') or ('operator-pending-' + branch_id), 'operator_id', 100, True),
            'tax_verified': False,
            'tax_rate_bps': body.get('tax_rate_bps', 0),
            'packaging_flat_cents': body.get('packaging_flat_cents', 0),
            'packaging_verified': False,
            'capacity_per_slot': body.get('capacity_per_slot', 12),
            'capacity_is_assumption': boolean(body.get('capacity_is_assumption', True), 'capacity_is_assumption'),
            'maps_url': body.get('maps_url') or '',
            'website': body.get('website') or '',
            'source_id': text(body.get('source_id', ''), 'source_id', 80),
        }
        if branch['maps_url'] and not str(branch['maps_url']).startswith('https://'):
            fail(400, 'url', 'El mapa debe usar HTTPS.')
        integer(branch['tax_rate_bps'], 'tax_rate_bps', 0, 10000)
        self.validate_branch(branch)
        ctx.db.execute('INSERT INTO branches(id,data) VALUES(?,?)', (branch_id, dumps(branch)))
        self.branch_ids.add(branch_id)
        self.audit(ctx, 'branch.create', branch_id, branch_id, {'name': branch['name']})
        return Response({'branch': self.branch(ctx.db, branch_id)}, 201)

    def create_category(self, ctx, body):
        self.require(ctx, {'owner'})
        if set(body) - {'id', 'name', 'name_en'}:
            fail(400, 'category_fields', 'Campos de categoría inválidos.')
        category_id = text(body.get('id', ''), 'id', 60, True)
        if not re.fullmatch(r'[a-z0-9-]{1,60}', category_id):
            fail(400, 'category_id', 'Identificador de categoría inválido.')
        data = {'id': category_id, 'name': text(body.get('name', ''), 'name', 160, True), 'name_en': text(body.get('name_en', ''), 'name_en', 160)}
        old = ctx.db.execute('SELECT data FROM categories WHERE id=?', (category_id,)).fetchone()
        if old:
            if loads(old['data']) == data:
                return {'category': data, 'created': False}
            fail(409, 'category_exists', 'La categoría ya existe con otros datos.')
        ctx.db.execute('INSERT INTO categories VALUES(?,?)', (category_id, dumps(data)))
        self.audit(ctx, 'category.create', category_id, details={'name': data['name']})
        return Response({'category': data, 'created': True}, 201)

    def import_catalog(self, ctx, body):
        """Carga sedes, categorías y productos. Reejecutar la misma carga no duplica. Nace en borrador."""
        self.require(ctx, {'owner'})
        if set(body) - {'authorization_id', 'destination', 'branches', 'categories', 'products'}:
            fail(400, 'import_fields', 'Campos de importación inválidos.')
        destination = text(body.get('destination', 'catalog'), 'destination', 200, True)
        grant = self.require_authorization(ctx, 'import_production', destination, body.get('authorization_id'))
        counts = {'branches': {'created': 0, 'updated': 0, 'unchanged': 0},
                  'categories': {'created': 0, 'updated': 0, 'unchanged': 0},
                  'products': {'created': 0, 'updated': 0, 'unchanged': 0}}
        warnings = []
        for raw in body.get('branches') or []:
            if not isinstance(raw, dict) or not re.fullmatch(r'[a-z0-9-]{1,60}', str(raw.get('id', ''))):
                fail(400, 'branch_id', 'Sucursal de importación inválida.')
            branch = {**raw, 'verified': False, 'tax_verified': False, 'packaging_verified': False, 'price_verified': False}
            branch['ordering_enabled'] = False
            branch.setdefault('status', 'unverified')
            branch.setdefault('paused', False)
            branch.setdefault('hours', {})
            branch.setdefault('delivery_zones', [])
            self.validate_branch(branch)
            current = ctx.db.execute('SELECT data FROM branches WHERE id=?', (branch['id'],)).fetchone()
            if not current:
                ctx.db.execute('INSERT INTO branches(id,data) VALUES(?,?)', (branch['id'], dumps(branch)))
                self.branch_ids.add(branch['id'])
                counts['branches']['created'] += 1
                continue
            stored = loads(current['data'])
            comparable = {key: stored.get(key) for key in ('name', 'address', 'hours', 'whatsapp', 'phone', 'timezone', 'city')}
            incoming = {key: branch.get(key) for key in comparable}
            if comparable == incoming:
                counts['branches']['unchanged'] += 1
            else:
                stored.update({key: branch.get(key) for key in ('name', 'city', 'address', 'timezone', 'hours', 'whatsapp', 'phone', 'maps_url', 'website', 'source_id')})
                self.validate_branch(stored)
                ctx.db.execute('UPDATE branches SET data=?,version=version+1 WHERE id=?', (dumps(stored), branch['id']))
                counts['branches']['updated'] += 1
        for raw in body.get('categories') or []:
            if not isinstance(raw, dict) or not re.fullmatch(r'[a-z0-9-]{1,60}', str(raw.get('id', ''))):
                fail(400, 'category_id', 'Categoría de importación inválida.')
            data = {'id': raw['id'], 'name': text(raw.get('name', ''), 'name', 160, True), 'name_en': text(raw.get('name_en', ''), 'name_en', 160)}
            current = ctx.db.execute('SELECT data FROM categories WHERE id=?', (data['id'],)).fetchone()
            if not current:
                ctx.db.execute('INSERT INTO categories VALUES(?,?)', (data['id'], dumps(data)))
                counts['categories']['created'] += 1
            elif loads(current['data']) == data:
                counts['categories']['unchanged'] += 1
            else:
                ctx.db.execute('UPDATE categories SET data=? WHERE id=?', (dumps(data), data['id']))
                counts['categories']['updated'] += 1
        seen = set()
        for raw in body.get('products') or []:
            if not isinstance(raw, dict):
                fail(400, 'product', 'Producto de importación inválido.')
            if raw.get('price_verified') is True or raw.get('publication_status') not in (None, 'draft'):
                fail(400, 'publication_status', 'La importación solo crea borradores con precio sin verificar.')
            product = dict(raw)
            product['publication_status'] = 'draft'
            product['price_verified'] = False
            product_id = text(product.get('id') or '', 'id', 80, True)
            if not re.fullmatch(r'[a-z0-9-]{1,60}', product_id):
                fail(400, 'product_id', 'Identificador de producto inválido.')
            natural = product.get('sku') or product.get('slug') or product_id
            if natural in seen:
                fail(400, 'product_id', 'La carga repite una llave de producto.')
            seen.add(natural)
            branch_ids = product.get('branch_ids') or []
            known = {row['id'] for row in ctx.db.execute('SELECT id FROM branches')}
            if not isinstance(branch_ids, list) or not branch_ids or any(item not in known for item in branch_ids):
                fail(400, 'branch_ids', 'El producto apunta a una sede que no existe.')
            self.validate_product(product, ctx.db)
            existing = ctx.db.execute('SELECT * FROM products WHERE id=?', (product_id,)).fetchone()
            if not existing and (product.get('sku') or product.get('slug')):
                for row in ctx.db.execute('SELECT * FROM products'):
                    stored = loads(row['data'])
                    if (product.get('sku') and stored.get('sku') == product['sku']) or (product.get('slug') and stored.get('slug') == product['slug']):
                        existing = row
                        product_id = row['id']
                        product['id'] = product_id
                        break
            if not existing:
                ctx.db.execute('INSERT INTO products(id,data,archived) VALUES(?,?,0)', (product_id, dumps(product)))
                for branch_id in branch_ids:
                    price = product.get('branch_overrides', {}).get(branch_id, {}).get('price_cents', product.get('price_cents', 0))
                    ctx.db.execute('INSERT INTO offers(branch_id,product_id,price_cents,available,stock,price_verified) VALUES(?,?,?,0,0,0)',
                        (branch_id, product_id, price or 0))
                counts['products']['created'] += 1
                continue
            stored = loads(existing['data'])
            fields = ('name', 'name_en', 'description', 'description_en', 'category_id', 'sku', 'slug', 'branch_ids', 'modifiers', 'packaging_cents', 'price_cents', 'source_id', 'source_page', 'source_observed_at', 'branch_overrides')
            stored.update({key: product[key] for key in fields if key in product and product[key] is not None})
            stored['publication_status'] = stored.get('publication_status') or 'draft'
            stored['price_verified'] = False
            if dumps(stored) == existing['data']:
                counts['products']['unchanged'] += 1
            else:
                ctx.db.execute('UPDATE products SET data=?,version=version+1 WHERE id=?', (dumps(stored), product_id))
                counts['products']['updated'] += 1
            for branch_id in branch_ids:
                price = (stored.get('branch_overrides') or {}).get(branch_id, {}).get('price_cents', stored.get('price_cents', 0)) or 0
                offer = ctx.db.execute('SELECT * FROM offers WHERE branch_id=? AND product_id=?', (branch_id, product_id)).fetchone()
                if not offer:
                    ctx.db.execute('INSERT INTO offers(branch_id,product_id,price_cents,available,stock,price_verified) VALUES(?,?,?,0,0,0)',
                        (branch_id, product_id, price))
                elif offer['price_cents'] != price:
                    ctx.db.execute('UPDATE offers SET price_cents=?,price_verified=0,version=version+1 WHERE branch_id=? AND product_id=?',
                        (price, branch_id, product_id))
                    self.record_sensitive(ctx, 'price_change', 'offer:' + branch_id + ':' + product_id, 'Precio actualizado por importación')
                    warnings.append({'product_id': product_id, 'branch_id': branch_id, 'message': 'Precio actualizado y queda sin verificar'})
        self.record_authorization_use(ctx, grant, 'imported')
        self.audit(ctx, 'catalog.import', grant['id'], details={'counts': counts, 'destination': destination})
        return {'ok': True, 'counts': counts, 'warnings': warnings, 'publication_status': 'draft', 'price_verified': False, 'authorization_id': grant['id']}

    def admin_lists(self, ctx, path, q):
        branches = self.permitted_branches(ctx, q.get('branch_id'))
        marks = ','.join('?' for _ in branches) or 'NULL'
        if path == '/admin/surveys':
            rows = self.survey_rows(ctx.db, branches, q)
            return {'items': [dict(row) for row in rows[:1000]], 'kpis': self.survey_kpis(rows)}
        if path == '/admin/customers':
            customers = {}
            for order in self.filtered_orders(ctx.db, branches, q):
                customer = loads(order['customer'])
                key = order['user_id'] or hashlib.sha256((customer.get('email') or customer['phone']).encode()).hexdigest()
                if key not in customers:
                    customers[key] = {'id': key, 'name': customer['name'], 'email': customer.get('email'), 'phone': customer['phone'],
                                      'orders': 0, 'total_cents': 0, 'last_order_at': order['created_at'], 'branch_ids': []}
                customers[key]['orders'] += 1
                customers[key]['total_cents'] += order['paid_cents'] - order['refunded_cents']
                if order['branch_id'] not in customers[key]['branch_ids']:
                    customers[key]['branch_ids'].append(order['branch_id'])
            return {'items': list(customers.values())[:1000]}
        if path == '/admin/loyalty':
            rows = ctx.db.execute(f'SELECT l.id,l.user_id,l.branch_id,l.order_id,l.points,l.kind,l.created_at,u.name FROM ledger l JOIN users u ON u.id=l.user_id WHERE branch_id IN ({marks}) ORDER BY l.rowid DESC LIMIT 1000', branches)
            items = [dict(r) for r in rows]
            # Summaries cover the full permitted ledger, independently of the activity list limit.
            aggregates = """COUNT(DISTINCT user_id) AS members, COUNT(*) AS movements,
                COALESCE(SUM(CASE WHEN kind='earn' AND points>0 THEN points ELSE 0 END),0) AS points_earned,
                COALESCE(SUM(CASE WHEN kind='redeem' AND points<0 THEN -points ELSE 0 END),0) AS points_redeemed,
                COALESCE(SUM(CASE WHEN kind='redemption_return' AND points>0 THEN points ELSE 0 END),0) AS points_returned,
                COALESCE(SUM(CASE WHEN kind='earn_refund_reverse' AND points<0 THEN -points ELSE 0 END),0) AS points_reversed,
                COALESCE(SUM(points),0) AS net_points"""
            stats = dict(ctx.db.execute(f'SELECT {aggregates} FROM ledger WHERE branch_id IN ({marks})', branches).fetchone())
            grouped = {r['branch_id']: dict(r) for r in ctx.db.execute(
                f'SELECT branch_id,{aggregates} FROM ledger WHERE branch_id IN ({marks}) GROUP BY branch_id', branches)}
            empty = {key: 0 for key in stats}
            by_branch = [{'branch_id': branch_id, 'name': self.branch(ctx.db, branch_id)['name'],
                          **grouped.get(branch_id, empty)} for branch_id in branches]
            return {'items': items, 'mode': self.mode, 'rules': self.loyalty(ctx.db),
                    'stats': stats, 'by_branch': by_branch}
        sql = f'SELECT * FROM audit WHERE branch_id IN ({marks})'
        if ctx.user['role'] == 'owner':
            sql += ' OR branch_id IS NULL'
        rows = ctx.db.execute(sql + ' ORDER BY id DESC LIMIT 1000', branches)
        return {'items': [{**dict(row), 'details': loads(row['details'])} for row in rows]}

    def export(self, ctx, q):
        branches = self.permitted_branches(ctx, q.get('branch_id'))
        if q.get('kind', 'orders') != 'orders':
            fail(400, 'export_kind', 'Solo se admite exportación de pedidos.')
        output = io.StringIO(newline='')
        writer = csv.writer(output)
        writer.writerow(['number', 'branch_id', 'created_at_utc', 'status', 'payment_status', 'total_cents', 'paid_cents', 'refunded_cents', 'currency'])
        for order in self.filtered_orders(ctx.db, branches, q):
            values = [order[k] for k in ('number', 'branch_id', 'created_at', 'status', 'payment_status', 'total_cents', 'paid_cents', 'refunded_cents')] + ['mxn']
            writer.writerow(["'" + str(v) if isinstance(v, str) and v.lstrip().startswith(('=', '+', '-', '@', '\t', '\r')) else v for v in values])
        self.audit(ctx, 'orders.export', branch_id=q.get('branch_id'), details={'branches': branches})
        filename = self.brand.get('orders_export') or 'orders.csv'
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,79}', str(filename)):
            filename = 'orders.csv'
        return Response(output.getvalue(), headers={'Content-Type': 'text/csv; charset=utf-8', 'Content-Disposition': 'attachment; filename="' + filename + '"'})

    def admin_users(self, ctx, method, user_id, body):
        self.require(ctx, {'owner'})
        if method == 'GET' and not user_id:
            return {'items': [self.user_json(row) | {'active': bool(row['active'])} for row in ctx.db.execute('SELECT * FROM users ORDER BY created_at')]}
        if method not in ('POST', 'PATCH') or (method == 'POST' and user_id):
            fail(405, 'method', 'Método no permitido.')
        old = ctx.db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone() if user_id else None
        if method == 'PATCH' and not old:
            fail(404, 'user', 'Usuario no encontrado.')
        if set(body) - {'name', 'email', 'password', 'role', 'branch_ids', 'active'}:
            fail(400, 'user_fields', 'Campos de usuario inválidos.')
        role = body.get('role', old['role'] if old else '')
        branches = body.get('branch_ids', loads(old['branch_ids']) if old else [])
        if role not in ROLES or not isinstance(branches, list) or any(not isinstance(b, str) or b not in self.branch_ids for b in branches) or len(set(branches)) != len(branches):
            fail(400, 'role', 'Rol o alcance inválido.')
        if role in STAFF - {'owner'} and not branches:
            fail(400, 'branch_scope', 'El personal requiere al menos una sucursal.')
        active = boolean(body.get('active', bool(old['active']) if old else True), 'active')
        if old and old['role'] == 'owner' and old['active'] and (role != 'owner' or not active):
            if ctx.db.execute("SELECT COUNT(*) AS n FROM users WHERE role='owner' AND active=1").fetchone()['n'] <= 1:
                fail(409, 'last_owner', 'No se puede desactivar o degradar al último propietario.')
        name = text(body.get('name', old['name'] if old else ''), 'name', 120, True)
        mail = email(body.get('email', old['email'] if old else ''))
        hashed = password_hash(body['password']) if body.get('password') else old['password_hash'] if old else password_hash('')
        user_id = user_id or uid('usr_')
        if old:
            ctx.db.execute('UPDATE users SET name=?,email=?,password_hash=?,role=?,branch_ids=?,active=? WHERE id=?', (name, mail, hashed, role, dumps(branches), int(active), user_id))
            if any(k in body for k in ('role', 'branch_ids', 'active', 'password')):
                ctx.db.execute('DELETE FROM sessions WHERE user_id=?', (user_id,))
        else:
            ctx.db.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?,0,?)', (user_id, mail, name, hashed, role, dumps(branches), int(active), now()))
        self.audit(ctx, 'user.update' if old else 'user.create', user_id, details={'role': role, 'branch_ids': branches, 'active': active})
        return {'user': self.user_json(ctx.db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()) | {'active': active}}

    def scope(self, ctx, scope):
        self.require(ctx, {'owner', 'manager', 'editor'})
        if scope == 'global':
            self.require(ctx, {'owner'})
        else:
            self.branch(ctx.db, scope)
            self.require(ctx, {'owner', 'manager', 'editor'}, scope)
        return scope

    def lang(self, value):
        if value not in ('es', 'en'):
            fail(400, 'lang', 'Idioma no admitido.')
        return value

    def content_state(self, db, scope, lang):
        row = db.execute('SELECT * FROM cms WHERE scope=? AND lang=?', (scope, lang)).fetchone()
        if not row:
            db.execute('INSERT INTO cms(scope,lang) VALUES(?,?)', (scope, lang))
            row = db.execute('SELECT * FROM cms WHERE scope=? AND lang=?', (scope, lang)).fetchone()
        def version(version_id):
            if not version_id:
                return None
            r = db.execute('SELECT * FROM content_versions WHERE id=?', (version_id,)).fetchone()
            return dict(r) | {'data': loads(r['data'])}
        draft = version(row['draft_id']) or {'id': None, 'version': 0, 'data': {}, 'status': 'draft'}
        versions = [dict(r) for r in db.execute('SELECT id,version,status,created_at,created_by FROM content_versions WHERE scope=? AND lang=? ORDER BY version DESC LIMIT 100', (scope, lang))]
        return {'draft': draft, 'published': version(row['published_id']), 'versions': versions}

    def published_content(self, db, branch_id, lang):
        self.lang(lang)
        merged = {}
        for scope in ('global', branch_id):
            row = db.execute('SELECT v.data FROM cms c JOIN content_versions v ON v.id=c.published_id WHERE c.scope=? AND c.lang=?', (scope, lang)).fetchone()
            if row:
                merged.update(loads(row['data']))
        return merged

    def validate_content_url(self, ctx, url, require_approved=False):
        url = text(url, 'media.url', 1000, True)
        if url.startswith('/assets/') and not url.startswith('//'):
            candidate = (self.app_dir / 'public' / url.lstrip('/')).resolve()
            if not candidate.is_relative_to(self.app_dir / 'public' / 'assets') or not candidate.is_file():
                fail(400, 'media_url', 'Activo local no encontrado.')
            if candidate.suffix.lower() not in ('.jpg', '.jpeg', '.png', '.webp', '.gif', '.avif', '.svg'):
                fail(400, 'media_type', 'Tipo de activo no permitido.')
            return
        match = re.fullmatch(r'/api/v1/media/([A-Za-z0-9_-]+)/file', url)
        if match:
            media = ctx.db.execute('SELECT * FROM media WHERE id=?', (match[1],)).fetchone()
            if not media:
                fail(400, 'media', 'Activo no encontrado.')
            if media['type'] != 'image':
                fail(400, 'media_type', 'Hero y galería requieren imágenes.')
            self.media_scope(ctx, media)
            if require_approved and media['rights_status'] != 'approved':
                fail(409, 'media_rights', 'Aprueba derechos del activo antes de publicarlo.')
            return
        fail(400, 'media_url', 'Usa un activo de la biblioteca o /assets/ local.')

    def validate_content(self, ctx, data, publishing=False):
        if not isinstance(data, dict) or set(data) - {'hero_title', 'hero_subtitle', 'announcement', 'story', 'hero_image', 'cta_label', 'gallery', 'sections', 'content_verified'}:
            fail(400, 'content_fields', 'Campos de contenido inválidos.')
        for key, value in data.items():
            if key in ('gallery', 'sections', 'content_verified'):
                continue
            text(value, key, 12000 if key == 'story' else 2000)
            if '<script' in value.lower() or '<iframe' in value.lower():
                fail(400, 'content_html', 'El contenido admite texto, no scripts o iframes.')
            if key == 'hero_image' and value:
                self.validate_content_url(ctx, value, publishing)
        if 'content_verified' in data:
            boolean(data['content_verified'], 'content_verified')
        gallery = data.get('gallery', [])
        if not isinstance(gallery, list) or len(gallery) > 30:
            fail(400, 'gallery', 'Galería inválida.')
        for item in gallery:
            if not isinstance(item, dict) or set(item) - {'url', 'alt'}:
                fail(400, 'gallery', 'Elemento de galería inválido.')
            self.validate_content_url(ctx, item.get('url', ''), publishing)
            text(item.get('alt', ''), 'alt', 500, publishing)
        sections = data.get('sections', {})
        if not isinstance(sections, dict) or len(sections) > 30 or any(not isinstance(k, str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,60}', k) or not isinstance(v, bool) for k, v in sections.items()):
            fail(400, 'sections', 'Secciones deben ser un objeto de valores booleanos.')

    def cms(self, ctx, method, path, q, body):
        self.require(ctx, {'owner', 'manager', 'editor'})
        if path in ('/cms/content', '/cms/preview', '/cms/submit', '/cms/publish', '/cms/restore'):
            scope = self.scope(ctx, q.get('scope', 'global') if method == 'GET' else body.get('scope', 'global'))
            lang = self.lang(q.get('lang', 'es') if method == 'GET' else body.get('lang', 'es'))
            state = self.content_state(ctx.db, scope, lang)
            if method == 'GET' and path == '/cms/content':
                return state
            if method == 'GET' and path == '/cms/preview':
                return {'data': state['draft']['data'], 'version': state['draft']['version'], 'scope': scope, 'lang': lang}
            if (method == 'PUT' and path == '/cms/content') or (method == 'POST' and path in ('/cms/submit', '/cms/publish', '/cms/restore')):
                expected = integer(body.get('expected_version'), 'expected_version', 0)
                if expected != state['draft']['version']:
                    fail(409, 'cms_conflict', 'Otro editor actualizó este contenido. Recarga para comparar.', {'current_version': state['draft']['version']})
                if path != '/cms/content' and 'data' in body:
                    fail(400, 'cms_workflow', 'Guarda cambios como borrador antes de revisar o publicar.')
                data = body.get('data', state['draft']['data'])
                status = 'draft'
                if path == '/cms/restore':
                    source = ctx.db.execute('SELECT * FROM content_versions WHERE id=? AND scope=? AND lang=?', (body.get('version_id'), scope, lang)).fetchone()
                    if not source:
                        fail(404, 'version', 'Versión no encontrada en este alcance.')
                    data = loads(source['data'])
                elif path == '/cms/submit':
                    status = 'review'
                elif path == '/cms/publish':
                    self.require(ctx, {'owner', 'manager'})
                    if state['draft']['status'] != 'review':
                        fail(409, 'cms_review', 'Envía el borrador a revisión antes de publicarlo.')
                    grant = self.require_authorization(ctx, 'publish', 'cms:' + scope + ':' + lang, body.get('authorization_id'))
                    status = 'published'
                self.validate_content(ctx, data, status == 'published')
                version_id, version = uid('ver_'), expected + 1
                ctx.db.execute('INSERT INTO content_versions VALUES(?,?,?,?,?,?,?,?)', (version_id, scope, lang, version, dumps(data), status, ctx.user['id'], now()))
                cursor = ctx.db.execute('UPDATE cms SET draft_id=?,version=? WHERE scope=? AND lang=? AND version=?', (version_id, version, scope, lang, expected))
                if cursor.rowcount != 1:
                    fail(409, 'cms_conflict', 'El contenido cambió durante la operación.')
                if status == 'published':
                    ctx.db.execute('UPDATE cms SET published_id=? WHERE scope=? AND lang=?', (version_id, scope, lang))
                    self.record_authorization_use(ctx, grant, 'published')
                self.audit(ctx, 'cms.' + (path.rsplit('/', 1)[-1]), version_id, None if scope == 'global' else scope, {'scope': scope, 'lang': lang, 'version': version})
                return self.content_state(ctx.db, scope, lang)
        if path == '/cms/media' and method == 'GET':
            return self.media_list(ctx, q)
        if path == '/cms/media' and method == 'POST':
            return self.media_upload(ctx, body)
        match = re.fullmatch(r'/cms/media/([A-Za-z0-9_-]+)', path)
        if match and method == 'PATCH':
            return self.media_update(ctx, match[1], body)
        match = re.fullmatch(r'/cms/briefs(?:/([A-Za-z0-9_-]+))?', path)
        if match:
            return self.briefs(ctx, method, match[1], q, body)
        fail(404, 'not_found', 'Ruta de CMS no encontrada.')

    def media_scope(self, ctx, media):
        self.require(ctx, {'owner', 'manager', 'editor'})
        branches = loads(media['branch_ids'])
        if ctx.user['role'] != 'owner' and (not branches or not set(branches).issubset(set(loads(ctx.user['branch_ids'])))):
            fail(403, 'media_scope', 'Este activo no pertenece a tu alcance editorial.')

    def media_json(self, row):
        return {key: row[key] for key in ('id', 'type', 'alt', 'rights_status', 'rights_note', 'source_url', 'author', 'mime', 'origin', 'created_at')} | {
            'url': '/api/v1/media/' + row['id'] + '/file', 'thumbnail_url': '/api/v1/media/' + row['id'] + '/thumbnail',
            'tags': loads(row['tags']), 'branch_ids': loads(row['branch_ids'])}

    def media_list(self, ctx, q):
        try:
            page, limit = int(q.get('page', 1)), int(q.get('limit', 48))
        except (ValueError, TypeError):
            fail(400, 'pagination', 'Página inválida.')
        integer(page, 'page', 1, 100000)
        integer(limit, 'limit', 1, 100)
        branch_id = q.get('branch_id')
        if branch_id:
            self.scope(ctx, branch_id)
        search = text(q.get('q', ''), 'q', 200).casefold()
        rows = []
        for row in ctx.db.execute('SELECT * FROM media ORDER BY created_at DESC,id'):
            branches = loads(row['branch_ids'])
            if ctx.user['role'] != 'owner' and (not branches or not set(branches).issubset(set(loads(ctx.user['branch_ids'])))):
                continue
            if branch_id and branch_id not in branches:
                continue
            if search and search not in (row['alt'] + ' ' + row['tags'] + ' ' + row['source_url']).casefold():
                continue
            rows.append(row)
        return {'items': [self.media_json(r) for r in rows[(page - 1) * limit:page * limit]], 'total': len(rows), 'page': page}

    def media_update(self, ctx, media_id, body):
        row = ctx.db.execute('SELECT * FROM media WHERE id=?', (media_id,)).fetchone()
        if not row:
            fail(404, 'media', 'Activo no encontrado.')
        self.media_scope(ctx, row)
        if set(body) - {'alt', 'tags', 'branch_ids', 'rights_status', 'rights_note', 'source_url', 'author'}:
            fail(400, 'media_fields', 'Campos de activo inválidos.')
        values = {**dict(row), **body}
        values['branch_ids'] = body.get('branch_ids', loads(row['branch_ids']))
        values['tags'] = body.get('tags', loads(row['tags']))
        if not isinstance(values['branch_ids'], list) or any(not isinstance(b, str) or b not in self.branch_ids for b in values['branch_ids']):
            fail(400, 'media_branches', 'Sucursales inválidas.')
        if ctx.user['role'] != 'owner' and (not values['branch_ids'] or not set(values['branch_ids']).issubset(set(loads(ctx.user['branch_ids'])))):
            fail(403, 'media_scope', 'No puedes ampliar el alcance del activo.')
        if not isinstance(values['tags'], list) or len(values['tags']) > 30:
            fail(400, 'tags', 'Etiquetas inválidas.')
        for tag in values['tags']:
            text(tag, 'tag', 80, True)
        for field in ('alt', 'rights_note', 'source_url', 'author'):
            text(values[field], field, 2000 if field == 'rights_note' else 1000)
        if values['rights_status'] not in ('pending_review', 'approved', 'rejected'):
            fail(400, 'rights_status', 'Estado de derechos inválido.')
        if values['rights_status'] == 'approved':
            self.require(ctx, {'owner', 'manager'})
            if not all(values[field].strip() for field in ('alt', 'rights_note', 'source_url', 'author')) or not values['source_url'].startswith('https://'):
                fail(400, 'rights_evidence', 'La aprobación requiere alt, fuente HTTPS, autor y evidencia de derechos.')
        ctx.db.execute('UPDATE media SET alt=?,tags=?,branch_ids=?,rights_status=?,rights_note=?,source_url=?,author=? WHERE id=?',
            (values['alt'], dumps(values['tags']), dumps(values['branch_ids']), values['rights_status'], values['rights_note'], values['source_url'], values['author'], media_id))
        self.audit(ctx, 'media.update', media_id, values['branch_ids'][0] if len(values['branch_ids']) == 1 else None, {'rights_status': values['rights_status']})
        return {'media': self.media_json(ctx.db.execute('SELECT * FROM media WHERE id=?', (media_id,)).fetchone())}

    def media_upload(self, ctx, body):
        branch_id = body.get('branch_id')
        if branch_id:
            self.scope(ctx, branch_id)
        elif ctx.user['role'] != 'owner':
            fail(403, 'media_scope', 'Selecciona una sucursal de tu alcance.')
        name = text(body.get('filename', ''), 'filename', 200, True)
        if Path(name).name != name or name.startswith('.'):
            fail(400, 'filename', 'Nombre de archivo inválido.')
        encoded = body.get('upload_base64')
        if not isinstance(encoded, str) or len(encoded) > 34 * 1024 * 1024:
            fail(413, 'upload_size', 'Archivo demasiado grande.')
        try:
            content = base64.b64decode(encoded, validate=True)
        except (ValueError, TypeError):
            fail(400, 'upload_base64', 'Archivo base64 inválido.')
        mime, extension = sniff_media(content)
        if body.get('mime') != mime:
            fail(400, 'upload_mime', 'El contenido no coincide con el MIME declarado.')
        limit = (24 if mime.startswith('video/') else 8) * 1024 * 1024
        if not content or len(content) > limit:
            fail(413, 'upload_size', 'Límite: 8 MiB por imagen y 24 MiB por video.')
        digest = hashlib.sha256(content).hexdigest()
        folder = self.storage.directory / 'uploads'
        folder.mkdir(exist_ok=True, mode=0o700)
        destination = folder / (digest + extension)
        if not destination.exists():
            fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, 'wb') as handle:
                handle.write(content)
        media_id = uid('med_')
        ctx.db.execute('INSERT INTO media VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
            (media_id, 'video' if mime.startswith('video/') else 'image', str(destination), str(destination), text(body.get('alt', ''), 'alt', 500),
             '[]', dumps([branch_id] if branch_id else []), 'pending_review', '', '', '', mime, digest, 'upload', now()))
        self.audit(ctx, 'media.upload', media_id, branch_id, {'sha256': digest, 'bytes': len(content), 'mime': mime})
        return Response({'media': self.media_json(ctx.db.execute('SELECT * FROM media WHERE id=?', (media_id,)).fetchone())}, 201)

    def media_file(self, media_id, session_token, thumbnail=False):
        with self.storage.transaction() as db:
            row = db.execute('SELECT * FROM media WHERE id=?', (media_id,)).fetchone()
            if not row:
                fail(404, 'media', 'Activo no encontrado.')
            user_row = db.execute('SELECT u.* FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires_at>? AND u.active=1', (token_hash(session_token), time.time())).fetchone() if session_token else None
            user = self.user_json(user_row)
            authenticated = user and user['role'] in {'owner', 'manager', 'editor'} and (user['role'] == 'owner' or (loads(row['branch_ids']) and set(loads(row['branch_ids'])).issubset(set(user['branch_ids']))))
            published = False
            if row['rights_status'] == 'approved':
                needle = '/api/v1/media/' + media_id + '/file'
                for content in db.execute('SELECT v.data FROM cms c JOIN content_versions v ON v.id=c.published_id'):
                    data = loads(content['data'])
                    if data.get('hero_image') == needle or any(g.get('url') == needle for g in data.get('gallery', [])):
                        published = True
                        break
            if not published and row['rights_status'] == 'approved':
                published = any(loads(p['data']).get('image') == '/api/v1/media/' + media_id + '/file' for p in db.execute('SELECT data FROM products WHERE archived=0'))
            if not authenticated and not published:
                fail(401 if not user else 403, 'media_private', 'Este activo requiere acceso editorial.')
            path = Path(row['thumbnail_path'] if thumbnail and row['thumbnail_path'] else row['path']).resolve()
            valid_roots = [self.project_dir / 'media-hub' / 'media', self.project_dir / 'media-hub' / 'previews', self.storage.directory / 'uploads']
            if not any(path.is_relative_to(root) for root in valid_roots) or not path.is_file():
                fail(404, 'media_file', 'Archivo no disponible.')
            return path, mimetypes.guess_type(path)[0] or row['mime']

    def briefs(self, ctx, method, brief_id, q, body):
        if method == 'GET' and not brief_id:
            branch_id = q.get('branch_id')
            if branch_id:
                self.scope(ctx, branch_id)
            rows = []
            for row in ctx.db.execute('SELECT * FROM briefs ORDER BY created_at DESC LIMIT 1000'):
                if branch_id and row['branch_id'] != branch_id:
                    continue
                if ctx.user['role'] != 'owner' and row['branch_id'] not in loads(ctx.user['branch_ids']):
                    continue
                rows.append(dict(row))
            return {'items': rows}
        old = ctx.db.execute('SELECT * FROM briefs WHERE id=?', (brief_id,)).fetchone() if brief_id else None
        if method not in ('POST', 'PATCH') or (method == 'POST' and brief_id):
            fail(405, 'method', 'Método no permitido.')
        if method == 'PATCH' and not old:
            fail(404, 'brief', 'Brief no encontrado.')
        if old:
            self.scope(ctx, old['branch_id'] or 'global')
        if set(body) - {'title', 'channel', 'branch_id', 'status', 'scheduled_for', 'body', 'asset_id'}:
            fail(400, 'brief_fields', 'Campos de brief inválidos.')
        data = {**(dict(old) if old else {'status': 'idea', 'scheduled_for': None, 'body': '', 'asset_id': None, 'branch_id': None}), **body}
        self.scope(ctx, data['branch_id'] or 'global')
        title = text(data.get('title', ''), 'title', 200, True)
        content = text(data.get('body', ''), 'body', 12000)
        if data.get('channel') not in ('instagram', 'facebook', 'tiktok', 'web', 'whatsapp') or data['status'] not in ('idea', 'draft', 'review', 'approved', 'scheduled', 'done'):
            fail(400, 'brief_status', 'Canal o estado editorial inválido.')
        if ctx.user['role'] == 'editor' and data['status'] in ('approved', 'scheduled', 'done'):
            fail(403, 'brief_approval', 'Un responsable debe aprobar la planificación.')
        if data.get('scheduled_for'):
            try:
                scheduled = datetime.fromisoformat(data['scheduled_for'].replace('Z', '+00:00'))
                if scheduled.tzinfo is None:
                    fail(400, 'scheduled_for', 'Incluye zona horaria al programar.')
            except (ValueError, TypeError):
                fail(400, 'scheduled_for', 'Fecha de planificación inválida.')
        if data.get('asset_id'):
            media = ctx.db.execute('SELECT * FROM media WHERE id=?', (data['asset_id'],)).fetchone()
            if not media:
                fail(400, 'asset_id', 'Activo no encontrado.')
            self.media_scope(ctx, media)
            if data['status'] in ('approved', 'scheduled', 'done') and media['rights_status'] != 'approved':
                fail(409, 'media_rights', 'El activo debe tener derechos aprobados.')
        brief_id = brief_id or uid('brief_')
        if old:
            ctx.db.execute('UPDATE briefs SET title=?,channel=?,branch_id=?,status=?,scheduled_for=?,body=?,asset_id=?,updated_at=? WHERE id=?', (title, data['channel'], data['branch_id'], data['status'], data['scheduled_for'], content, data['asset_id'], now(), brief_id))
        else:
            ctx.db.execute('INSERT INTO briefs VALUES(?,?,?,?,?,?,?,?,?,?)', (brief_id, title, data['channel'], data['branch_id'], data['status'], data['scheduled_for'], content, data['asset_id'], now(), now()))
        self.audit(ctx, 'brief.update' if old else 'brief.create', brief_id, data['branch_id'], {'status': data['status']})
        return {'brief': dict(ctx.db.execute('SELECT * FROM briefs WHERE id=?', (brief_id,)).fetchone())}


def sniff_media(data):
    """Validate image containers and signatures; uploaded SVG/HTML is never accepted."""
    import struct
    import zlib
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        position, seen_ihdr, seen_data, seen_end = 8, False, False, False
        while position + 12 <= len(data):
            size = struct.unpack('>I', data[position:position + 4])[0]
            kind = data[position + 4:position + 8]
            end = position + 12 + size
            if end > len(data):
                break
            payload = data[position + 8:position + 8 + size]
            expected = struct.unpack('>I', data[position + 8 + size:end])[0]
            if zlib.crc32(kind + payload) & 0xffffffff != expected:
                fail(400, 'upload_signature', 'PNG corrupto.')
            if not seen_ihdr:
                if kind != b'IHDR' or size != 13:
                    fail(400, 'upload_signature', 'PNG inválido.')
                width, height = struct.unpack('>II', payload[:8])
                if not 0 < width <= 12000 or not 0 < height <= 12000 or width * height > 40000000:
                    fail(400, 'upload_dimensions', 'Dimensiones de imagen excesivas.')
                seen_ihdr = True
            if kind == b'IDAT':
                seen_data = True
            if kind == b'IEND' and size == 0:
                seen_end = True
                if end != len(data):
                    fail(400, 'upload_signature', 'PNG contiene datos posteriores al cierre.')
                break
            position = end
        if not (seen_ihdr and seen_data and seen_end):
            fail(400, 'upload_signature', 'PNG truncado.')
        return 'image/png', '.png'
    if data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9'):
        position, dimensions, scan = 2, False, False
        while position + 4 < len(data):
            if data[position] != 255:
                fail(400, 'upload_signature', 'JPEG inválido.')
            marker = data[position + 1]
            if marker == 255:
                position += 1
                continue
            if marker == 218:
                scan = True
                break
            size = int.from_bytes(data[position + 2:position + 4], 'big')
            if size < 2 or position + size + 2 > len(data):
                fail(400, 'upload_signature', 'JPEG truncado.')
            if marker in (192, 193, 194):
                if size < 8:
                    fail(400, 'upload_signature', 'JPEG sin dimensiones.')
                height = int.from_bytes(data[position + 5:position + 7], 'big')
                width = int.from_bytes(data[position + 7:position + 9], 'big')
                if not 0 < width <= 12000 or not 0 < height <= 12000 or width * height > 40000000:
                    fail(400, 'upload_dimensions', 'Dimensiones de imagen excesivas.')
                dimensions = True
            position += size + 2
        if not dimensions or not scan:
            fail(400, 'upload_signature', 'JPEG no contiene imagen válida.')
        return 'image/jpeg', '.jpg'
    if data[:4] == b'RIFF' and len(data) >= 30 and data[8:12] == b'WEBP' and int.from_bytes(data[4:8], 'little') + 8 == len(data) and data[12:16] in (b'VP8 ', b'VP8L', b'VP8X'):
        return 'image/webp', '.webp'
    if len(data) >= 24 and data[4:8] == b'ftyp' and data[8:12] in (b'isom', b'iso2', b'mp41', b'mp42', b'avc1', b'M4V '):
        pos, types = 0, set()
        while pos + 8 <= len(data):
            size = int.from_bytes(data[pos:pos + 4], 'big')
            kind = data[pos + 4:pos + 8]
            if size == 1 and pos + 16 <= len(data):
                size = int.from_bytes(data[pos + 8:pos + 16], 'big')
            if size == 0:
                size = len(data) - pos
            if size < 8 or pos + size > len(data):
                fail(400, 'upload_signature', 'Contenedor MP4 inválido.')
            types.add(kind)
            pos += size
        if pos != len(data) or not {b'ftyp', b'moov', b'mdat'}.issubset(types):
            fail(400, 'upload_signature', 'MP4 incompleto.')
        return 'video/mp4', '.mp4'
    fail(400, 'upload_signature', 'Solo se admiten PNG, JPEG, WebP y MP4 con estructura válida. SVG/HTML están bloqueados.')
