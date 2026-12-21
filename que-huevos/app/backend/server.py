#!/usr/bin/env python3
"""Local application server. python3 backend/server.py --port 8108 --demo"""
import argparse
import fcntl
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import ip_address
import json
import mimetypes
import os
from pathlib import Path
import re
import sys
from urllib.parse import parse_qs, unquote, urlencode, urlsplit

from security import APIError
from service import Application

PUBLIC_ROUTES = {'', 'menu', 'sucursales', 'pedir', 'checkout', 'pedido', 'pago-demo', 'club', 'opina', 'privacidad', 'terminos', 'experiencia', 'admin', 'operacion', 'cms', 'ayuda', 'ecosistema', 'qr', 'licencias', 'links'}
STATIC_EXTENSIONS = {'.html', '.css', '.js', '.json', '.png', '.jpg', '.jpeg', '.gif', '.webp', '.avif', '.svg', '.ico', '.woff', '.woff2', '.ttf', '.mp4', '.webm', '.vtt', '.srt', '.txt', '.csv', '.xlsx', '.pdf', '.zip', '.sha256'}

def request_client_ip(peer, real_ip, trust_loopback_proxy=False):
    """Trust one proxy-overwritten IP only from an explicitly enabled local proxy."""
    if not trust_loopback_proxy or not real_ip or '%' in real_ip:
        return peer
    try:
        if ip_address(peer).is_loopback:
            return str(ip_address(real_ip))
    except ValueError:
        pass
    return peer

class Handler(BaseHTTPRequestHandler):
    server_version = 'QueHuevos/1'
    protocol_version = 'HTTP/1.1'
    timeout = 20

    @property
    def app(self):
        return self.server.app

    def session_token(self):
        try:
            jar = cookies.SimpleCookie(self.headers.get('Cookie', ''))
            return jar['qh_session'].value if 'qh_session' in jar else ''
        except cookies.CookieError:
            return ''

    def log_message(self, format, *args):
        # No URL, token, address, body or cookie enters access logs.
        if len(args) >= 2:
            sys.stderr.write('http status=' + str(args[1]) + '\n')

    def common_headers(self, content_type='application/json; charset=utf-8'):
        self.send_header('Content-Type', content_type)
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        # Only the private homepage preview may be framed, and only by the same origin (CMS live editor).
        parts = urlsplit(self.path)
        framable = parts.path in {'/', '/index.html'} and re.search(r'(?:^|&)preview=', parts.query or '') is not None
        self.send_header('X-Frame-Options', 'SAMEORIGIN' if framable else 'DENY')
        self.send_header('Permissions-Policy', 'camera=(), microphone=(), geolocation=(self)')
        self.send_header('Cache-Control', 'no-store')
        if self.app.secure_transport:
            self.send_header('Strict-Transport-Security', 'max-age=31536000')
        # Legacy internal reports use inline scripts; business app uses external modules.
        inline = " 'unsafe-inline'" if self.path.startswith(('/analisis/', '/media-hub/')) else ''
        frames = 'https://www.google.com https://maps.google.com'
        # Homepage social posts load inside cross-origin frames, only on request.
        # Their scripts never gain permission to execute in the application document.
        if parts.path in {'/', '/index.html'}:
            frames += ' https://www.instagram.com'
        if parts.path in {'/cms/', '/cms/index.html'}:
            frames += " 'self'"
        ancestors = "'self'" if framable else "'none'"
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'" + inline + "; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; font-src 'self'; connect-src 'self'; frame-src " + frames + "; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors " + ancestors)

    def send_json(self, body, status=200, headers=None):
        data = (body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)).encode()
        self.send_response(status)
        headers = dict(headers or {})
        self.common_headers(headers.pop('Content-Type', 'application/json; charset=utf-8'))
        for key, value in headers.items():
            self.send_header(key, value)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)

    def do_GET(self):
        self.handle_request()

    def do_HEAD(self):
        self.handle_request()

    def do_POST(self):
        self.handle_request()

    def do_PATCH(self):
        self.handle_request()

    def do_PUT(self):
        self.handle_request()

    def handle_request(self):
        try:
            split = urlsplit(self.path)
            path = unquote(split.path)
            if '\x00' in path or '\\' in path or any(part in ('.', '..') for part in path.split('/')):
                self.send_json({'error': {'code': 'path', 'message': 'Ruta inválida.'}}, 400)
                return
            if path.startswith('/api/v1/media/') and self.command in ('GET', 'HEAD'):
                match = re.fullmatch(r'/api/v1/media/([A-Za-z0-9_-]+)/(file|thumbnail)', path)
                if match:
                    target, mime = self.app.media_file(match[1], self.session_token(), match[2] == 'thumbnail')
                    self.send_file(target, mime)
                    return
            if path.startswith('/api/v1/'):
                raw, body = b'', {}
                if self.command not in ('GET', 'HEAD'):
                    if self.headers.get('Transfer-Encoding'):
                        self.send_json({'error': {'code': 'transfer_encoding', 'message': 'Se requiere Content-Length.'}}, 400)
                        self.close_connection = True
                        return
                    try:
                        length = int(self.headers.get('Content-Length', 0))
                    except ValueError:
                        length = -1
                    max_body = 35 * 1024 * 1024 if path == '/api/v1/cms/media' else 1024 * 1024
                    if not 0 <= length <= max_body:
                        self.send_json({'error': {'code': 'body_size', 'message': 'Solicitud demasiado grande.'}}, 413)
                        self.close_connection = True
                        return
                    if self.headers.get_content_type() != 'application/json':
                        self.send_json({'error': {'code': 'content_type', 'message': 'Usa application/json.'}}, 415)
                        self.close_connection = True
                        return
                    self.connection.settimeout(20)
                    raw = self.rfile.read(length)
                    if len(raw) != length:
                        self.close_connection = True
                        return
                    if path != '/api/v1/webhooks/stripe':
                        try:
                            body = json.loads(raw or b'{}')
                        except (ValueError, UnicodeDecodeError):
                            self.send_json({'error': {'code': 'json', 'message': 'JSON inválido.'}}, 400)
                            return
                query = {key: values[-1] for key, values in parse_qs(split.query, keep_blank_values=True).items()}
                real_ips = self.headers.get_all('X-Real-IP', [])
                client_ip = request_client_ip(self.client_address[0], real_ips[0] if len(real_ips) == 1 else '',
                                              self.app.env.get('QH_TRUST_LOOPBACK_PROXY') == '1')
                response = self.app.request('GET' if self.command == 'HEAD' else self.command, path[len('/api/v1'):], query, body,
                    self.session_token(), self.headers.get('X-CSRF-Token', ''), dict(self.headers), raw, client_ip)
                self.send_json(response.body, response.status, response.headers)
                return
            if self.command not in ('GET', 'HEAD'):
                self.send_json({'error': {'code': 'method', 'message': 'Método no permitido.'}}, 405)
                return
            self.static(path)
        except APIError as error:
            self.send_json({'error': {'code': error.code, 'message': error.message}}, error.status)
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            self.close_connection = True
        except Exception:
            # Error details are not returned to clients; traceback excludes request bodies/secrets.
            import traceback
            traceback.print_exc()
            self.send_json({'error': {'code': 'internal', 'message': 'No se pudo completar la operación.'}}, 500)

    def static(self, path):
        archive = next((name for name in ('media-hub', 'analisis')
                        if path == '/' + name or path.startswith('/' + name + '/')), None)
        if archive or path == '/entrega' or path.startswith('/entrega/'):
            user = self.app.current_user(self.session_token())
            if not user and ('text/html' in self.headers.get('Accept', '').lower()
                             or self.headers.get('Sec-Fetch-Mode') == 'navigate'):
                self.send_response(302)
                self.common_headers('text/html; charset=utf-8')
                self.send_header('Location', '/admin/?' + urlencode({'next': self.path}))
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
            if not user or user['role'] not in {'owner', 'manager', 'editor'}:
                message = 'Inicia sesión en Administración para consultar este contenido.' if not user else 'Tu cuenta no tiene permiso para consultar este contenido.'
                self.send_json({'error': {'code': 'staff_required', 'message': message}}, 401 if not user else 403)
                return
        if archive:
            prefix = archive
            relative = path[len('/' + prefix):].lstrip('/') or 'index.html'
            # Existing archive is shared brand editorial evidence; financial/customer API remains branch-scoped.
            first = relative.split('/')[0]
            allowed = {'assets', 'data', 'media', 'previews', 'transcripts', 'docs'} if prefix == 'media-hub' else {'assets', 'docs'}
            if '/' in relative and first not in allowed:
                self.send_json({'error': {'code': 'not_found', 'message': 'Archivo no disponible.'}}, 404)
                return
            if '/' not in relative and Path(relative).suffix.lower() != '.html':
                self.send_json({'error': {'code': 'not_found', 'message': 'Archivo no disponible.'}}, 404)
                return
            root = self.app.project_dir / prefix
            candidate = (root / relative).resolve()
        else:
            root = self.app.app_dir / 'public'
            relative = path.lstrip('/')
            candidate = (root / relative).resolve()
            if candidate.is_dir():
                candidate = candidate / 'index.html'
            if not candidate.is_file():
                first = relative.split('/')[0]
                if first in PUBLIC_ROUTES:
                    shell = root / first / 'index.html'
                    candidate = shell if shell.is_file() else root / 'index.html'
                else:
                    self.send_json({'error': {'code': 'not_found', 'message': 'Ruta no encontrada.'}}, 404)
                    return
        if not candidate.is_relative_to(root.resolve()) or not candidate.is_file() or candidate.suffix.lower() not in STATIC_EXTENSIONS or any(part.startswith('.') for part in candidate.relative_to(root.resolve()).parts):
            self.send_json({'error': {'code': 'not_found', 'message': 'Archivo no disponible.'}}, 404)
            return
        self.send_file(candidate, mimetypes.guess_type(candidate)[0] or 'application/octet-stream')

    def send_file(self, path, mime):
        size = path.stat().st_size
        start, end, status = 0, size - 1, 200
        range_header = self.headers.get('Range')
        if range_header:
            match = re.fullmatch(r'bytes=(\d*)-(\d*)', range_header)
            if not match or not (match[1] or match[2]):
                self.send_json({'error': {'code': 'range', 'message': 'Rango no válido.'}}, 416)
                return
            if not match[1]:
                start = max(0, size - int(match[2]))
            else:
                start = int(match[1])
                end = min(size - 1, int(match[2])) if match[2] else size - 1
            if start >= size or start > end:
                self.send_json({'error': {'code': 'range', 'message': 'Rango fuera del archivo.'}}, 416)
                return
            status = 206
        length = max(0, end - start + 1)
        self.send_response(status)
        self.common_headers(mime + ('; charset=utf-8' if mime.startswith('text/') else ''))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(length))
        if status == 206:
            self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.end_headers()
        if self.command != 'HEAD':
            with path.open('rb') as handle:
                handle.seek(start)
                remaining = length
                while remaining:
                    block = handle.read(min(1024 * 1024, remaining))
                    if not block:
                        break
                    self.wfile.write(block)
                    remaining -= len(block)


def configured_base_url(demo, port, env=None):
    env = os.environ if env is None else env
    return env.get('QH_BASE_URL') or ('http://127.0.0.1:' + str(port) if demo else '')


def main():
    parser = argparse.ArgumentParser(description='Runtime de restaurante · servidor local/API')
    parser.add_argument('--port', type=int, default=8108)
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--data-dir', default=str(Path(__file__).resolve().parents[1] / '.local'))
    parser.add_argument('--seed', default=None)
    parser.add_argument('--demo', action='store_true')
    args = parser.parse_args()
    if args.demo and args.host not in ('127.0.0.1', 'localhost', '::1'):
        parser.error('--demo solo puede escuchar en loopback.')
    if not 1 <= args.port <= 65535:
        parser.error('Puerto inválido.')
    os.umask(0o077)
    data_dir = Path(args.data_dir).resolve()
    data_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock = (data_dir / 'server.lock').open('a+')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        parser.error('Ya existe una instancia usando este directorio de datos.')
    base_url = configured_base_url(args.demo, args.port)
    try:
        app = Application(data_dir, seed_path=args.seed, demo=args.demo, base_url=base_url)
    except (ValueError, APIError) as error:
        parser.error(str(error))
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    server.app = app
    print(f'{app.brand.get("name", "Restaurante")} [{app.mode}] {app.base_url}', flush=True)
    print('Datos privados: ' + str(data_dir), flush=True)
    if args.demo:
        print('Accesos de demostración: ' + str(data_dir / 'ACCESOS-LOCALES.txt'), flush=True)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        lock.close()

if __name__ == '__main__':
    main()
