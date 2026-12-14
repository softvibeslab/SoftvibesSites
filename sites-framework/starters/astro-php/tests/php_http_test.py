#!/usr/bin/env python3
"""Exercise a temporary CMS deployment with random, disposable credentials."""
import base64
import http.cookiejar
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


class CMSHTTPTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not shutil.which('php'):
            raise unittest.SkipTest('PHP no disponible: instalar PHP 8.1+ para ejecutar pruebas HTTP.')
        if not (ROOT / 'dist/index.html').exists():
            raise RuntimeError('Ejecuta npm run build antes de test:php.')
        cls.temp = tempfile.TemporaryDirectory(prefix='cms-http-test-')
        cls.directory = Path(cls.temp.name)
        cls.web = cls.directory / 'dist'
        shutil.copytree(ROOT / 'dist', cls.web)
        (cls.directory / 'scripts').mkdir()
        shutil.copyfile(ROOT / 'scripts/dev-router.php', cls.directory / 'scripts/dev-router.php')
        cls.password = secrets.token_urlsafe(24)
        cls.token = secrets.token_urlsafe(32)
        hashed = subprocess.check_output(['php', '-r', 'echo password_hash(stream_get_contents(STDIN), PASSWORD_DEFAULT);'], input=cls.password.encode()).decode()
        config = {'user': 'test-editor', 'password_hash': hashed, 'state_token': cls.token, 'contact_email': ''}
        # JSON via base64 avoids interpolating arbitrary strings into PHP syntax.
        encoded = base64.b64encode(json.dumps(config).encode()).decode()
        (cls.web / 'admin/config.local.php').write_text("<?php return json_decode(base64_decode('" + encoded + "'), true);")
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0))
            cls.port = sock.getsockname()[1]
        cls.url = f'http://127.0.0.1:{cls.port}'
        cls.log = tempfile.TemporaryFile()
        cls.server = subprocess.Popen(['php', '-S', f'127.0.0.1:{cls.port}', '-t', str(cls.web), str(cls.directory / 'scripts/dev-router.php')], stdout=cls.log, stderr=cls.log)
        cls.jar = http.cookiejar.CookieJar()
        cls.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cls.jar))
        for _ in range(100):
            try:
                urllib.request.urlopen(cls.url + '/admin/', timeout=0.2).close()
                break
            except (OSError, urllib.error.URLError):
                time.sleep(0.05)
        else:
            cls.tearDownClass()
            raise RuntimeError('El servidor PHP no inició.')

    @classmethod
    def tearDownClass(cls):
        cls.server.terminate()
        cls.server.wait(timeout=5)
        cls.log.close()
        cls.temp.cleanup()

    def request(self, path, data=None, headers=None, method=None):
        if isinstance(data, dict):
            data = urllib.parse.urlencode(data).encode()
        request = urllib.request.Request(self.url + path, data=data, headers=headers or {}, method=method)
        try:
            response = self.opener.open(request, timeout=5)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            return response.status, response.read().decode(), response.geturl()

    @staticmethod
    def csrf(body):
        return re.search(r'name="csrf" value="([a-f0-9]+)"', body).group(1)

    def test_complete_editor_flow_and_boundaries(self):
        status, body, url = self.request('/admin/panel.php')
        self.assertEqual(status, 200)
        self.assertTrue(url.endswith('/admin/index.php'))
        self.assertEqual(self.request('/admin/index.php', {'usuario': 'test-editor', 'clave': self.password})[0], 403)
        _, login, _ = self.request('/admin/index.php')
        status, panel, url = self.request('/admin/index.php', {'usuario': 'test-editor', 'clave': self.password, 'csrf': self.csrf(login)})
        self.assertEqual(status, 200)
        self.assertTrue(url.endswith('/admin/panel.php'))
        csrf = self.csrf(panel)
        self.assertEqual(self.request('/admin/copies.php', {'action': 'save', 'copy[hero-titulo]': 'No permitido'})[0], 403)
        status, body, _ = self.request('/admin/copies.php', {'csrf': csrf, 'action': 'save', 'copy[hero-titulo]': '<strong onclick="alert(1)">Título seguro</strong>'})
        self.assertEqual(status, 200)
        rendered = (self.web / 'index.html').read_text()
        self.assertIn('<strong>Título seguro</strong>', rendered)
        self.assertNotIn('onclick="alert(1)"', rendered)
        status, body, _ = self.request('/admin/content.php', {
            'csrf': csrf, 'action': 'save', 'collection': 'properties', 'id': 'nueva-demo',
            'title': 'Nueva demostración', 'summary': 'Una ficha de prueba', 'price': '100',
            'currency': 'MXN', 'area': '50', 'type': 'departamento', 'zone': 'centro',
            'location': 'Ciudad de ejemplo', 'image': '/img/demo/property.svg',
            'demo': 'on', 'status': 'venta', 'body': 'Descripción verificable.',
        })
        self.assertEqual(status, 200)
        self.assertIn('Contenido guardado', body)
        content = json.loads(self.request('/admin/content.php?export=1')[1])
        self.assertTrue(content['properties']['nueva-demo']['demo'])
        # SVG is intentionally rejected even when a logged-in editor uploads it.
        boundary = '----upload-test-' + secrets.token_hex(8)
        upload = (f'--{boundary}\r\nContent-Disposition: form-data; name="csrf"\r\n\r\n{csrf}\r\n'
                  f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="bad.svg"\r\nContent-Type: image/svg+xml\r\n\r\n<svg xmlns="http://www.w3.org/2000/svg"/>\r\n--{boundary}--\r\n').encode()
        status, body, _ = self.request('/admin/media.php', upload, {'Content-Type': 'multipart/form-data; boundary=' + boundary})
        self.assertEqual(status, 200)
        self.assertIn('formato de imagen no está permitido', body)
        self.assertEqual(self.request('/admin/state.php')[0], 403)
        headers = {'Authorization': 'Bearer ' + self.token, 'Content-Type': 'application/json'}
        status, exported, _ = self.request('/admin/state.php', headers=headers)
        self.assertEqual(status, 200)
        state = json.loads(exported)
        self.assertNotIn('password_hash', state)
        self.assertNotIn(self.token, exported)
        invalid = {'version': 1, 'copies': {'hero-titulo': 'No escribir'}, 'settings': {'calendar_url': 'javascript:alert(1)'}}
        self.assertEqual(self.request('/admin/state.php', json.dumps(invalid).encode(), headers)[0], 400)
        self.assertEqual((self.web / 'index.html').read_text(), rendered)
        invalid = {'version': 1, 'content': {'properties': {'../escape': {}}}}
        self.assertEqual(self.request('/admin/state.php', json.dumps(invalid).encode(), headers)[0], 400)
        state['copies']['hero-titulo'] = 'Restaurado por API'
        self.assertEqual(self.request('/admin/state.php', json.dumps(state).encode(), headers)[0], 200)
        self.assertIn('Restaurado por API', (self.web / 'index.html').read_text())
        status, backup, _ = self.request('/admin/backup.php?download=1')
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(backup)['version'], 1)
        # Restore the exported backup through the same multipart form as an editor.
        boundary = '----cms-test-' + secrets.token_hex(8)
        upload = (f'--{boundary}\r\nContent-Disposition: form-data; name="csrf"\r\n\r\n{csrf}\r\n'
                  f'--{boundary}\r\nContent-Disposition: form-data; name="backup"; filename="backup.json"\r\nContent-Type: application/json\r\n\r\n{backup}\r\n--{boundary}--\r\n').encode()
        status, body, _ = self.request('/admin/backup.php', upload, {'Content-Type': 'multipart/form-data; boundary=' + boundary})
        self.assertEqual(status, 200)
        self.assertIn('Respaldo restaurado', body)
        for path in ['/admin/storage/content.json', '/admin/config.local.php', '/admin/storage/.htaccess']:
            self.assertEqual(self.request(path)[0], 404)
        self.assertEqual(self.request('/admin/logout.php')[0], 405)
        self.assertEqual(self.request('/admin/logout.php', {'csrf': 'incorrecto'})[0], 403)
        _, _, url = self.request('/admin/logout.php', {'csrf': csrf})
        self.assertTrue(url.endswith('/admin/index.php'))
        self.assertTrue(self.request('/admin/panel.php')[2].endswith('/admin/index.php'))
        (self.web / 'admin/config.local.php').unlink()
        self.assertIn('Configuración pendiente', self.request('/admin/index.php')[1])


if __name__ == '__main__':
    unittest.main(verbosity=2)
