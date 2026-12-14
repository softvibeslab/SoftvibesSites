"""Stripe hosted checkout REST adapter. No card data enters this application."""
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from security import APIError, fail

class Stripe:
    API_VERSION = '2024-06-20'
    def __init__(self, base_url, env=None):
        env = os.environ if env is None else env
        self.key = env.get('STRIPE_SECRET_KEY', '')
        self.webhook_secret = env.get('STRIPE_WEBHOOK_SECRET', '')
        self.account = env.get('STRIPE_ACCOUNT_ID', '')
        self.allow_live = env.get('QH_ALLOW_LIVE_PAYMENTS') == '1'
        self.base_url = base_url.rstrip('/')
        if self.key and not self.key.startswith(('sk_test_', 'sk_live_')):
            raise ValueError('STRIPE_SECRET_KEY debe ser una clave secreta de Stripe.')
        if self.key.startswith('sk_live_') and not self.allow_live:
            raise ValueError('Cobros live bloqueados: falta QH_ALLOW_LIVE_PAYMENTS=1 y autorización externa.')

    @property
    def configured(self):
        return bool(self.key and self.webhook_secret)

    @property
    def mode(self):
        return 'stripe_live' if self.key.startswith('sk_live_') else 'stripe_test'

    def call(self, path, payload, idempotency_key):
        if not self.configured:
            fail(503, 'payments_unconfigured', 'Pasarela no configurada.')
        headers = {'Authorization': 'Bearer ' + self.key, 'Stripe-Version': self.API_VERSION,
                   'Content-Type': 'application/x-www-form-urlencoded', 'Idempotency-Key': idempotency_key}
        if self.account:
            headers['Stripe-Account'] = self.account
        request = urllib.request.Request('https://api.stripe.com/v1/' + path,
            data=urllib.parse.urlencode(payload).encode(), headers=headers, method='POST')
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                value = json.loads(response.read(1024 * 1024))
            if not isinstance(value, dict):
                raise ValueError()
            return value
        except (urllib.error.URLError, TimeoutError, ValueError):
            fail(502, 'payment_provider', 'La pasarela no confirmó la operación. Consulta su estado antes de reintentar.')

    def checkout(self, order, product_name='Pedido'):
        return self.call('checkout/sessions', {
            'mode': 'payment', 'payment_method_types[0]': 'card',
            'client_reference_id': order['id'], 'metadata[order_id]': order['id'],
            'payment_intent_data[metadata][order_id]': order['id'],
            'line_items[0][price_data][currency]': 'mxn',
            'line_items[0][price_data][unit_amount]': order['total_cents'],
            'line_items[0][price_data][product_data][name]': str(product_name or 'Pedido') + ' · ' + order['number'],
            'line_items[0][quantity]': 1,
            'success_url': self.base_url + '/pedido/?token=' + order['token'] + '&checkout=return',
            'cancel_url': self.base_url + '/pedido/?token=' + order['token'] + '&checkout=cancel',
        }, 'checkout-' + order['id'])

    def refund(self, order, refund):
        if not order['stripe_payment_intent']:
            fail(409, 'payment_reference', 'No existe referencia conciliada del pago.')
        return self.call('refunds', {'payment_intent': order['stripe_payment_intent'],
            'amount': refund['amount_cents'], 'metadata[order_id]': order['id'],
            'metadata[refund_id]': refund['id']}, 'refund-' + refund['id'])
