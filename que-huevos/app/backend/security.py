"""Small explicit security primitives; no third-party runtime dependency."""
import hashlib
import hmac
import re
import secrets
import time
from datetime import datetime, timezone

class APIError(Exception):
    def __init__(self, status, code, message, details=None):
        self.status, self.code, self.message, self.details = status, code, message, details
        super().__init__(message)

def fail(status, code, message, details=None):
    raise APIError(status, code, message, details)

def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')

def iso(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')

def uid(prefix=''):
    return prefix + secrets.token_hex(12)

def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()

def password_hash(password):
    validate_password(password)
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 310000)
    return f'pbkdf2_sha256$310000${salt.hex()}${digest.hex()}'

def password_matches(password, encoded):
    try:
        method, rounds, salt, expected = encoded.split('$')
        if method != 'pbkdf2_sha256' or not isinstance(password, str) or len(password) > 512:
            return False
        actual = hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), int(rounds)).hex()
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False

def validate_password(password):
    if not isinstance(password, str) or not 12 <= len(password) <= 128:
        fail(400, 'password', 'La contraseña debe tener de 12 a 128 caracteres.')

def integer(value, label, low=0, high=100000000):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        fail(400, 'invalid_field', f'{label} debe ser entero entre {low} y {high}.')
    return value

def text(value, label, maximum=500, required=False):
    if not isinstance(value, str) or len(value) > maximum or (required and not value.strip()):
        fail(400, 'invalid_field', f'{label} no es válido.')
    if any(ord(c) < 32 and c not in '\n\r\t' for c in value):
        fail(400, 'invalid_field', f'{label} contiene caracteres no permitidos.')
    return value.strip()

def email(value):
    value = text(value, 'email', 254, True).lower()
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', value):
        fail(400, 'email', 'Correo no válido.')
    return value

def boolean(value, label):
    if not isinstance(value, bool):
        fail(400, 'invalid_field', f'{label} debe ser booleano.')
    return value

def verify_stripe_signature(raw, header, secret, clock=None):
    if not secret:
        fail(503, 'webhook_unconfigured', 'Webhook no configurado.')
    try:
        parts = [part.split('=', 1) for part in header.split(',')]
        timestamps = [v for k, v in parts if k == 't']
        if len(timestamps) != 1:
            raise ValueError()
        stamp = int(timestamps[0])
        signatures = [v for k, v in parts if k == 'v1']
        if abs((time.time() if clock is None else clock) - stamp) > 300:
            raise ValueError()
        expected = hmac.new(secret.encode(), str(stamp).encode() + b'.' + raw, hashlib.sha256).hexdigest()
        if not any(hmac.compare_digest(expected, sig) for sig in signatures):
            raise ValueError()
    except (ValueError, TypeError):
        fail(400, 'invalid_signature', 'Firma de webhook inválida o vencida.')
