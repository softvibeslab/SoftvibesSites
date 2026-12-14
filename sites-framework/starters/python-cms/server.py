#!/usr/bin/env python3
"""Standalone editorial CMS. One process, JSON persistence, no dependencies."""
import argparse
import copy
import datetime
import hashlib
import hmac
import html
import json
import math
import os
from pathlib import Path
import re
import secrets
import signal
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import quote, urlsplit, parse_qs

ROOT = Path(__file__).resolve().parent
LIMIT = 65536
DEMO = {"schema_version": "1.0", "project_id": "estudio-demo", "brand": {"name": "Estudio Demo", "tagline": "Servicios con claridad", "description": "Una demostración ficticia para preparar tu próximo sitio.", "accent": "#136f63"}, "niche": "professional-services", "locale": "es-MX", "timezone": "America/Mexico_City", "currency": "MXN", "domain": "https://example.com", "demo": True, "contact": {"email": "", "whatsapp": ""}, "conversion": {"label": "Preparar consulta", "goal": "consultation"}, "offers": [{"id": "diagnostico", "title": "Diagnóstico", "description": "Revisa prioridades y próximos pasos.", "price": None}], "faq": [{"question": "¿Cómo comenzar?", "answer": "Define el alcance y confirma los datos antes de publicar."}], "findings": [], "starter": "python-cms", "modules": []}

class RequestError(Exception):
    def __init__(self, status, message):
        self.status = status
        super().__init__(message)

def fail(status, message):
    raise RequestError(status, message)

def text(value, maximum, optional=False):
    if not isinstance(value, str) or len(value) > maximum or (not optional and not value.strip()):
        fail(422, "Contenido inválido o demasiado largo.")
    return value.strip()

def validate(value):
    if not isinstance(value, dict):
        fail(422, "Contenido inválido.")
    c = copy.deepcopy(DEMO)
    b = value.get("brand", {})
    if not isinstance(b, dict):
        fail(422, "Marca inválida.")
    for key, maximum in [("name", 100), ("tagline", 180), ("description", 2000)]:
        c["brand"][key] = text(b.get(key), maximum)
    if not isinstance(b.get("accent"), str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", b["accent"]):
        fail(422, "Color inválido.")
    c["brand"]["accent"] = b["accent"]
    contact = value.get("contact", {})
    if not isinstance(contact, dict):
        fail(422, "Contacto inválido.")
    c["contact"] = {"email": text(contact.get("email", ""), 200, True), "whatsapp": text(contact.get("whatsapp", ""), 15, True)}
    if c["contact"]["email"] and not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", c["contact"]["email"]):
        fail(422, "Correo inválido.")
    if c["contact"]["whatsapp"] and not re.fullmatch(r"[0-9]{7,15}", c["contact"]["whatsapp"]):
        fail(422, "WhatsApp inválido.")
    if not isinstance(value.get("conversion"), dict):
        fail(422, "Conversión inválida.")
    c["conversion"]["label"] = text(value["conversion"].get("label"), 100)
    if type(value.get("demo")) is not bool:
        fail(422, "Indica si el sitio es demostrativo.")
    c["demo"] = value["demo"]
    c["currency"] = text(value.get("currency", "MXN"), 3)
    if not re.fullmatch(r"[A-Z]{3}", c["currency"]):
        fail(422, "Moneda inválida.")
    for key in ["offers", "faq"]:
        if not isinstance(value.get(key), list) or len(value[key]) > 12:
            fail(422, "Máximo 12 ofertas y preguntas.")
    c["offers"] = []
    ids = set()
    for item in value["offers"]:
        if not isinstance(item, dict):
            fail(422, "Oferta inválida.")
        identifier = text(item.get("id"), 80)
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", identifier) or identifier in ids:
            fail(422, "ID de oferta inválido o duplicado.")
        ids.add(identifier)
        price = item.get("price")
        if price is not None and (type(price) not in (int, float) or not math.isfinite(price) or price < 0 or price > 1e9):
            fail(422, "Precio inválido.")
        c["offers"].append({"id": identifier, "title": text(item.get("title"), 180), "description": text(item.get("description"), 2000), "price": price})
    c["faq"] = []
    for item in value["faq"]:
        if not isinstance(item, dict):
            fail(422, "Pregunta inválida.")
        c["faq"].append({"question": text(item.get("question"), 180), "answer": text(item.get("answer"), 2000)})
    return c

def render(c, preview=False):
    e = html.escape
    b = c["brand"]
    contact = c["contact"]
    url = "https://wa.me/" + contact["whatsapp"] if contact["whatsapp"] else "mailto:" + quote(contact["email"]) if contact["email"] else ""
    notices = '<p class="notice">Borrador privado. Esta versión todavía no está publicada.</p>' if preview else ""
    if c["demo"]:
        notices += '<p class="notice">Demostración ficticia. Sustituye y confirma los datos antes de usar este sitio comercialmente.</p>'
    cta = f'<a class="button" href="{e(url)}">{e(c["conversion"]["label"])}</a>' if url else '<p class="muted">El canal de contacto todavía está por confirmar.</p>'
    offers = ""
    for item in c["offers"]:
        price = "" if item["price"] is None else f'<strong>{item["price"]:,.2f} {e(c["currency"])}</strong>'
        offers += f'<article class="card"><h3>{e(item["title"])}</h3><p>{e(item["description"])}</p>{price}</article>'
    faq = "".join(f'<details><summary>{e(item["question"])}</summary><p>{e(item["answer"])}</p></details>' for item in c["faq"])
    robots = '<meta name="robots" content="noindex,nofollow">' if preview or c["demo"] else ""
    theme = "/theme.css?preview=1" if preview else "/theme.css"
    return f'<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{e(b["description"])}">{robots}<title>{e(b["name"])}</title><link rel="stylesheet" href="/styles.css"><link rel="stylesheet" href="{theme}"></head><body><main><header><strong>{e(b["name"])}</strong><span class="tag">Servicios</span></header>{notices}<section class="hero"><p class="tag">{e(b["name"])}</p><h1>{e(b["tagline"])}</h1><p class="lead">{e(b["description"])}</p>{cta}</section><section><h2>Cómo podemos ayudarte</h2><div class="grid">{offers}</div></section><section><h2>Preguntas frecuentes</h2>{faq}</section><footer>{e(b["name"])}</footer></main></body></html>'

class Store:
    def __init__(self, directory, project_file=None, production=False):
        self.directory = Path(directory).resolve()
        if self.directory == ROOT / "public" or ROOT / "public" in self.directory.parents:
            raise ValueError("Los datos deben estar fuera de public/.")
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.path = self.directory / "state.json"
        if self.path.is_symlink():
            raise ValueError("state.json no puede ser un enlace simbólico.")
        if self.path.exists():
            self.db = json.loads(self.path.read_text())
            if self.db.get("version") != 1 or type(self.db.get("revision")) is not int or not isinstance(self.db.get("history"), list):
                raise ValueError("Almacenamiento inválido.")
            validate(self.db["draft"])
            validate(self.db["published"])
        else:
            project_file = Path(project_file or ROOT.parent / "project.json")
            seed = validate(json.loads(project_file.read_text())) if project_file.exists() else copy.deepcopy(DEMO)
            self.db = {"version": 1, "revision": 1, "publishedRevision": 1, "draft": seed, "published": copy.deepcopy(seed), "auth": None, "history": []}
        if production and not self.db["auth"]:
            raise ValueError("Crea primero tu contraseña en modo local antes de exponer el servidor.")
        self.lock = self.directory / "server.lock"
        try:
            with self.lock.open("x") as f:
                f.write(str(os.getpid()))
        except FileExistsError:
            raise ValueError("Directorio ocupado. Comprueba el PID antes de retirar un server.lock de un proceso terminado.")
        try:
            if not self.path.exists():
                self.save(self.db)
        except Exception:
            self.close()
            raise

    def save(self, value):
        temporary = self.path.with_suffix(".tmp")
        fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as f:
            json.dump(value, f, ensure_ascii=False, allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporary, self.path)
        self.db = value

    def close(self):
        self.lock.unlink(missing_ok=True)

    def view(self):
        d = self.db
        return {"content": d["draft"], "revision": d["revision"], "publishedRevision": d["publishedRevision"], "history": [{key: h[key] for key in ["id", "revision", "at", "action"]} for h in d["history"]]}

    def check_revision(self, body):
        if type(body.get("revision")) is not int or body["revision"] != self.db["revision"]:
            fail(409, "El contenido cambió. Recarga antes de continuar; conserva tus cambios aparte si los necesitas.")

    def mutate(self, action, content=None, publish=False):
        n = copy.deepcopy(self.db)
        n["history"].insert(0, {"id": secrets.token_hex(32), "revision": n["revision"], "at": datetime.datetime.now(datetime.timezone.utc).isoformat(), "action": "antes de " + action, "content": copy.deepcopy(n["draft"])})
        n["history"] = n["history"][:20]
        n["revision"] += 1
        if content is not None:
            n["draft"] = content
        if publish:
            n["published"] = copy.deepcopy(n["draft"])
            n["publishedRevision"] = n["revision"]
        self.save(n)
        return self.view()

def make_server(host="127.0.0.1", port=8777, directory=None, origin="", project_file=None):
    local = host in ["127.0.0.1", "localhost"]
    if origin and (urlsplit(origin).scheme != "https" or urlsplit(origin).path or urlsplit(origin).query or urlsplit(origin).fragment or urlsplit(origin).username or not urlsplit(origin).netloc):
        raise ValueError("PUBLIC_ORIGIN debe ser un origen HTTPS sin ruta.")
    if not local and not origin:
        raise ValueError("Fuera del modo local se requiere PUBLIC_ORIGIN HTTPS.")
    store = Store(directory or ROOT / ".local-data", project_file, bool(origin))
    sessions, attempts = {}, {}
    secure = bool(origin)

    class Handler(BaseHTTPRequestHandler):
        server_version = "EditorialCMS"
        def setup(self):
            super().setup()
            self.connection.settimeout(10)

        def log_message(self, *_):
            pass

        def send_value(self, status, value, content_type="application/json; charset=utf-8"):
            payload = json.dumps(value, ensure_ascii=False).encode() if content_type.startswith("application/json") else value.encode() if isinstance(value, str) else value
            self.send_response(status)
            for key, val in {"Content-Type": content_type, "Content-Length": str(len(payload)), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "Referrer-Policy": "same-origin", "X-Frame-Options": "DENY", "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"}.items():
                self.send_header(key, val)
            if getattr(self, "cookie", None):
                self.send_header("Set-Cookie", self.cookie)
            self.end_headers()
            self.wfile.write(payload)

        def session(self, create=True):
            sid = next((part.strip()[12:] for part in self.headers.get("Cookie", "").split(";") if part.strip().startswith("cms_session=")), None)
            s = sessions.get(sid)
            if s and s["expires"] < time.time():
                sessions.pop(sid, None)
                s = None
            if not s and create:
                for key in list(sessions):
                    if sessions[key]["expires"] < time.time():
                        sessions.pop(key)
                if len(sessions) >= 1000:
                    sessions.pop(next(iter(sessions)))
                s = {"id": secrets.token_hex(32), "csrf": secrets.token_hex(32), "authenticated": False, "expires": time.time() + 28800}
                sessions[s["id"]] = s
                self.set_cookie(s["id"])
            return s

        def set_cookie(self, sid):
            self.cookie = f'cms_session={sid}; Path=/; HttpOnly; SameSite=Strict; Max-Age={28800 if sid else 0}' + ("; Secure" if secure else "")

        def authenticated(self):
            s = self.session(False)
            if not s or not s["authenticated"]:
                fail(401, "Inicia sesión.")
            return s

        def read_body(self):
            if self.headers.get("Transfer-Encoding"):
                fail(400, "Transferencia no admitida.")
            if self.headers.get_content_type() != "application/json":
                fail(415, "Se requiere JSON.")
            try:
                size = int(self.headers.get("Content-Length", "-1"))
            except ValueError:
                fail(400, "Longitud inválida.")
            if size < 0:
                fail(411, "Se requiere longitud.")
            if size > LIMIT:
                fail(413, "Solicitud demasiado grande.")
            try:
                raw = self.rfile.read(size)
                if len(raw) != size:
                    fail(400, "Cuerpo incompleto.")
                value = json.loads(raw, parse_constant=lambda _: fail(400, "JSON inválido."))
            except (ValueError, UnicodeError):
                fail(400, "JSON inválido.")
            if not isinstance(value, dict):
                fail(400, "JSON inválido.")
            return value

        def handle_request(self):
            self.cookie = None
            try:
                if self.headers.get("Host") != urlsplit(self.server.public_origin).netloc:
                    fail(403, "Host no permitido.")
                p = urlsplit(self.path).path
                if self.command == "GET":
                    if p == "/api/session":
                        s = self.session()
                        return self.send_value(200, {"authenticated": s["authenticated"], "needsSetup": not store.db["auth"], "csrf": s["csrf"]})
                    if p == "/api/state":
                        self.authenticated()
                        return self.send_value(200, store.view())
                    if p == "/api/health":
                        return self.send_value(200, {"ok": True})
                    if p == "/theme.css":
                        preview = parse_qs(urlsplit(self.path).query).get("preview") == ["1"]
                        if preview:
                            self.authenticated()
                        content = store.db["draft" if preview else "published"]
                        return self.send_value(200, ":root{--brand-accent:" + content["brand"]["accent"] + "}", "text/css; charset=utf-8")
                    if p in ["/", "/preview/"]:
                        if p == "/preview/":
                            self.authenticated()
                        return self.send_value(200, render(store.db["published" if p == "/" else "draft"], p != "/"), "text/html; charset=utf-8")
                    routes = {"/admin/": ("admin.html", "text/html; charset=utf-8"), "/admin/app.js": ("app.js", "text/javascript; charset=utf-8"), "/styles.css": ("styles.css", "text/css; charset=utf-8")}
                    if p in routes:
                        name, mime = routes[p]
                        return self.send_value(200, (ROOT / "public" / name).read_bytes(), mime)
                    fail(404, "No encontrado.")
                if self.command not in ["POST", "PUT"]:
                    fail(405, "Método no permitido.")
                if self.headers.get("Origin") != self.server.public_origin:
                    fail(403, "Origen no permitido.")
                s = self.session(False)
                if not s or not hmac.compare_digest(self.headers.get("X-CSRF-Token", ""), s["csrf"]):
                    fail(403, "Sesión o CSRF inválido.")
                body = self.read_body()
                if self.command == "POST" and p in ["/api/setup", "/api/login"]:
                    ip = self.client_address[0]
                    rate = attempts.get(ip, {"count": 0, "until": 0})
                    if rate["until"] < time.time():
                        rate = {"count": 0, "until": time.time() + 600}
                    if rate["count"] >= 8:
                        fail(429, "Demasiados intentos; espera diez minutos.")
                    rate["count"] += 1
                    attempts[ip] = rate
                    password = text(body.get("password"), 128)
                    if len(password) < 12:
                        fail(422, "La contraseña necesita al menos 12 caracteres.")
                    if p == "/api/setup":
                        if store.db["auth"]:
                            fail(409, "El acceso inicial ya está cerrado.")
                        if secure or not local:
                            fail(403, "El acceso inicial solo se configura localmente.")
                        salt = secrets.token_hex(32)
                        n = copy.deepcopy(store.db)
                        n["auth"] = {"salt": salt, "hash": hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1, dklen=64).hex()}
                        store.save(n)
                    else:
                        auth = store.db["auth"]
                        if not auth or not hmac.compare_digest(hashlib.scrypt(password.encode(), salt=auth["salt"].encode(), n=16384, r=8, p=1, dklen=64).hex(), auth["hash"]):
                            fail(401, "Credenciales incorrectas.")
                    attempts.pop(ip, None)
                    sessions.pop(s["id"], None)
                    next_session = {"id": secrets.token_hex(32), "csrf": secrets.token_hex(32), "authenticated": True, "expires": time.time() + 28800}
                    sessions[next_session["id"]] = next_session
                    self.set_cookie(next_session["id"])
                    return self.send_value(200, {"authenticated": True, "csrf": next_session["csrf"]})
                self.authenticated()
                if p == "/api/logout" and self.command == "POST":
                    sessions.pop(s["id"], None)
                    self.set_cookie("")
                    return self.send_value(200, {"ok": True})
                if p == "/api/state" and self.command == "PUT":
                    store.check_revision(body)
                    return self.send_value(200, store.mutate("guardar", validate(body.get("content"))))
                if p == "/api/publish" and self.command == "POST":
                    store.check_revision(body)
                    return self.send_value(200, store.mutate("publicar", publish=True))
                if p == "/api/restore" and self.command == "POST":
                    store.check_revision(body)
                    old = next((h for h in store.db["history"] if h["id"] == body.get("historyId")), None)
                    if not old:
                        fail(404, "Versión no disponible.")
                    return self.send_value(200, store.mutate("restaurar", copy.deepcopy(old["content"])))
                fail(404, "No encontrado.")
            except RequestError as exc:
                self.send_value(exc.status, {"error": str(exc)})
            except (BrokenPipeError, ConnectionResetError, TimeoutError):
                pass
            except Exception as exc:
                print("Error interno:", type(exc).__name__, file=sys.stderr)
                self.send_value(500, {"error": "Error interno; consulta el proceso del servidor."})

        do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = handle_request

    try:
        server = HTTPServer((host, port), Handler)
    except Exception:
        store.close()
        raise
    server.public_origin = origin or f"http://{host}:{server.server_port}"
    server.store = store
    return server

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default=os.environ.get("HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8777")))
    parser.add_argument("--data-dir", default=os.environ.get("CMS_DATA_DIR", str(ROOT / ".local-data")))
    args = parser.parse_args()
    server = make_server(args.host, args.port, args.data_dir, os.environ.get("PUBLIC_ORIGIN", ""), os.environ.get("CMS_PROJECT_FILE"))
    def stop(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, stop)
    print(f"CMS disponible en {server.public_origin}/admin/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        server.store.close()

if __name__ == "__main__":
    main()
