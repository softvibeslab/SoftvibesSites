"""Intake, alta de sedes y categorías, carga idempotente y bitácora."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / 'app' / 'backend'))
import intake
from service import Application
from test_backend import Client


class IntakeTests(unittest.TestCase):
    def test_dry_run_reports_unverified_prices_and_writes_nothing(self):
        source = ROOT / 'intake' / 'ejemplo'
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory) / 'intake'
            shutil.copytree(source, folder)
            before = sorted(path.relative_to(folder).as_posix() for path in folder.rglob('*'))
            report = intake.preview(folder)
            after = sorted(path.relative_to(folder).as_posix() for path in folder.rglob('*'))
        self.assertEqual(before, after)
        self.assertTrue(report['ok'], report['errors'])
        self.assertFalse(report['wrote'])
        self.assertEqual(report['counts']['products'], 1)
        self.assertEqual(report['counts']['branches'], 1)
        self.assertEqual(report['prices_unverified'], 1)
        self.assertTrue(any('sin verificar' in item['message'] for item in report['warnings']))
        self.assertFalse(report['bundle']['products'][0]['price_verified'])
        self.assertEqual(report['bundle']['products'][0]['publication_status'], 'draft')
        self.assertEqual(report['bundle']['products'][0]['price_cents'], 14500)

    def test_dry_run_rejects_decimal_prices(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            shutil.copytree(ROOT / 'intake' / 'ejemplo', folder / 'intake')
            target = folder / 'intake'
            text = (target / 'productos.csv').read_text(encoding='utf-8').replace(',145,', ',145.50,')
            (target / 'productos.csv').write_text(text, encoding='utf-8')
            report = intake.preview(target)
        self.assertFalse(report['ok'])
        self.assertTrue(any(item['field'] == 'precio_mxn' for item in report['errors']))

    def test_apply_requires_authorization_and_is_one_time(self):
        script = ROOT / 'scripts' / 'import_intake.py'
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            log = folder / 'autorizaciones.jsonl'
            granted = subprocess.run([sys.executable, str(script), '--grant', '--authorizations', str(log),
                '--action', 'import_production', '--destination', 'intake', '--granted-by', 'roger'],
                capture_output=True, text=True, check=True)
            auth_id = json.loads(granted.stdout)['authorization']['id']
            first_line = log.read_text(encoding='utf-8')
            output = folder / 'seed.json'
            applied = subprocess.run([sys.executable, str(script), '--intake', str(ROOT / 'intake' / 'ejemplo'),
                '--apply', '--authorizations', str(log), '--authorization-id', auth_id,
                '--destination', 'intake', '--output', str(output)], capture_output=True, text=True)
            self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
            seed = json.loads(output.read_text(encoding='utf-8'))
            self.assertEqual(seed['products'][0]['price_verified'], False)
            self.assertEqual(seed['products'][0]['publication_status'], 'draft')
            snapshot = output.read_bytes()
            again = subprocess.run([sys.executable, str(script), '--intake', str(ROOT / 'intake' / 'ejemplo'),
                '--apply', '--authorizations', str(log), '--authorization-id', auth_id,
                '--destination', 'intake', '--output', str(folder / 'otro.json')], capture_output=True, text=True)
            self.assertNotEqual(again.returncode, 0)
            self.assertFalse((folder / 'otro.json').exists())
            self.assertEqual(output.read_bytes(), snapshot)
            lines = log.read_text(encoding='utf-8').splitlines()
            self.assertTrue(lines[0] in first_line)
            self.assertEqual(json.loads(lines[0])['kind'], 'grant')
            self.assertEqual(json.loads(lines[1])['kind'], 'use')


class RuntimeOnboardingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(__file__).resolve().parents[2]
        self.app = Application(self.tmp.name, demo=True, project_dir=self.project, env={})
        self.owner = Client(self.app)
        self.owner.login('owner')

    def authorize(self, action, destination):
        response = self.owner.call('POST', '/admin/authorizations', {
            'action': action, 'destination': destination, 'granted_by': 'roger', 'note': 'prueba'})
        self.assertEqual(response.status, 201, response.body)
        return response.body['id']

    def test_brand_comes_from_configuration(self):
        self.assertEqual(self.app.brand['name'], 'Qué Huevos')
        self.assertEqual(self.app.brand['colors']['sun'], '#ffb331')
        self.assertEqual(self.app.brand['logo'], '/assets/img/logo.jpg')
        self.assertTrue(self.app.brand['venue_experience'])
        self.assertTrue(str(self.app.storage.path).endswith('que-huevos.sqlite3'))
        data = self.owner.call('GET', '/bootstrap').body
        self.assertEqual(data['brand']['name'], 'Qué Huevos')
        self.assertEqual(data['brand']['contact']['website'], 'https://quehuevos.com.mx/')

    def test_another_brand_does_not_keep_the_pilot_name(self):
        folder = Path(self.tmp.name) / 'otro'
        app_dir = folder / 'app' / 'config'
        app_dir.mkdir(parents=True)
        seed = {'brand': {'slug': 'casa-prueba', 'currency': 'MXN'}, 'branches': [{
            'id': 'centro', 'name': 'Centro', 'timezone': 'America/Cancun', 'status': 'unverified',
            'ordering_enabled': True, 'hours': {day: [['00:00', '23:59']] for day in ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']},
            'whatsapp': '529840000000', 'operator_id': 'operator-pending-centro'}], 'categories': [], 'products': []}
        (app_dir / 'seed.json').write_text(json.dumps(seed), encoding='utf-8')
        (app_dir / 'brand.json').write_text(json.dumps({
            'name': 'Casa Prueba', 'colors': {'sun': '#112233'}, 'logo': '/assets/logo.svg',
            'contact': {'order_greeting': 'Hola {name}, mi pedido es {number}.'},
            'database_file': 'casa-prueba.sqlite3', 'demo_email_domain': 'demo.casa-prueba.local',
        }), encoding='utf-8')
        app = Application(folder / 'data', app_dir / 'seed.json', demo=True, project_dir=folder, env={})
        self.assertEqual(app.brand['name'], 'Casa Prueba')
        self.assertEqual(app.brand['colors']['sun'], '#112233')
        self.assertTrue(str(app.storage.path).endswith('casa-prueba.sqlite3'))
        self.assertIn('demo.casa-prueba.local', (folder / 'data' / 'ACCESOS-LOCALES.txt').read_text(encoding='utf-8'))

    def test_branch_category_and_branch_ids(self):
        guest = Client(self.app)
        self.assertEqual(guest.call('POST', '/admin/branches', {'id': 'norte', 'name': 'Norte'}).status, 401)
        created = self.owner.call('POST', '/admin/branches', {
            'id': 'norte', 'name': 'Norte', 'city': 'Ciudad', 'timezone': 'America/Cancun',
            'hours': {day: [['08:00', '16:00']] for day in ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']},
            'whatsapp': '529840000001'})
        self.assertEqual(created.status, 201, created.body)
        self.assertEqual(self.owner.call('POST', '/admin/branches', {'id': 'norte', 'name': 'Norte'}).status, 409)
        category = self.owner.call('POST', '/admin/categories', {'id': 'jugos', 'name': 'Jugos', 'name_en': 'Juices'})
        self.assertEqual(category.status, 201, category.body)
        again = self.owner.call('POST', '/admin/categories', {'id': 'jugos', 'name': 'Jugos', 'name_en': 'Juices'})
        self.assertEqual(again.status, 200, again.body)
        self.assertFalse(again.body['created'])
        product = self.owner.call('POST', '/admin/products', {
            'id': 'jugo-verde', 'category_id': 'jugos', 'name': 'Jugo verde', 'price_cents': 8000, 'branch_ids': ['norte']})
        self.assertEqual(product.status, 200, product.body)
        self.assertEqual(product.body['product']['branch_ids'], ['norte'])
        norte = self.owner.call('GET', '/admin/catalog', q={'branch_id': 'norte'}).body['products']
        playa = self.owner.call('GET', '/admin/catalog', q={'branch_id': 'playa'}).body['products']
        self.assertTrue(any(item['id'] == 'jugo-verde' for item in norte))
        self.assertFalse(any(item['id'] == 'jugo-verde' for item in playa))

    def test_import_is_idempotent_and_stays_draft_until_approved(self):
        bundle = intake.preview(ROOT / 'intake' / 'ejemplo')['bundle']
        bundle['branches'][0]['id'] = 'demo-centro'
        bundle['products'][0]['branch_ids'] = ['demo-centro']
        bundle['products'][0]['id'] = 'demo-chilaquiles'
        missing = self.owner.call('POST', '/admin/catalog/import', {'destination': 'catalog', **{key: bundle[key] for key in ('branches', 'categories', 'products')}})
        self.assertEqual(missing.status, 403)
        auth = self.authorize('import_production', 'catalog')
        first = self.owner.call('POST', '/admin/catalog/import', {
            'authorization_id': auth, 'destination': 'catalog',
            'branches': bundle['branches'], 'categories': bundle['categories'], 'products': bundle['products']})
        self.assertEqual(first.status, 200, first.body)
        self.assertEqual(first.body['counts']['products']['created'], 1)
        self.assertEqual(first.body['publication_status'], 'draft')
        public = self.owner.call('GET', '/bootstrap', q={'branch_id': 'demo-centro'}).body['products']
        self.assertFalse(any(item['id'] == 'demo-chilaquiles' for item in public))
        admin = self.owner.call('GET', '/admin/catalog', q={'branch_id': 'demo-centro'}).body['products']
        imported = next(item for item in admin if item['id'] == 'demo-chilaquiles')
        self.assertEqual(imported['publication_status'], 'draft')
        self.assertFalse(imported['price_verified'])
        self.assertFalse(imported['available'])
        second_auth = self.authorize('import_production', 'catalog')
        second = self.owner.call('POST', '/admin/catalog/import', {
            'authorization_id': second_auth, 'destination': 'catalog',
            'branches': bundle['branches'], 'categories': bundle['categories'], 'products': bundle['products']})
        self.assertEqual(second.status, 200, second.body)
        self.assertEqual(second.body['counts']['products']['created'], 0)
        again = self.owner.call('GET', '/admin/catalog', q={'branch_id': 'demo-centro'}).body['products']
        self.assertEqual(sum(item['id'] == 'demo-chilaquiles' for item in again), 1)
        reused = self.owner.call('POST', '/admin/catalog/import', {
            'authorization_id': second_auth, 'destination': 'catalog', 'products': bundle['products']})
        self.assertEqual(reused.status, 409)

    def test_authorization_log_is_append_only(self):
        auth = self.authorize('publish', 'cms:global:es')
        state = self.owner.call('GET', '/cms/content', q={'scope': 'global'}).body
        saved = self.owner.call('PUT', '/cms/content', {'scope': 'global', 'lang': 'es', 'expected_version': state['draft']['version'], 'data': {'hero_title': 'Borrador de prueba'}})
        review = self.owner.call('POST', '/cms/submit', {'scope': 'global', 'lang': 'es', 'expected_version': saved.body['draft']['version']})
        denied = self.owner.call('POST', '/cms/publish', {'scope': 'global', 'lang': 'es', 'expected_version': review.body['draft']['version']})
        self.assertEqual(denied.status, 403)
        self.assertEqual(denied.body['error']['code'], 'authorization_required')
        published = self.owner.call('POST', '/cms/publish', {
            'scope': 'global', 'lang': 'es', 'expected_version': review.body['draft']['version'], 'authorization_id': auth})
        self.assertEqual(published.status, 200, published.body)
        offer = self.owner.call('PATCH', '/admin/offers/playa/playa-001', {'price_cents': 19100})
        self.assertEqual(offer.status, 200, offer.body)
        log = self.owner.call('GET', '/admin/authorizations').body
        self.assertGreaterEqual(len(log['grants']), 2)
        self.assertTrue(any(row['action'] == 'publish' and row['destination'] == 'cms:global:es' and row['granted_by'] == 'roger' for row in log['grants']))
        self.assertTrue(any(row['action'] == 'price_change' and row['result'] == 'recorded' for row in log['uses']))
        self.assertTrue(any(row['authorization_id'] == auth and row['result'] == 'published' for row in log['uses']))
        self.assertEqual(self.owner.call('DELETE', '/admin/authorizations', {}).status, 404)
        self.assertEqual(self.owner.call('PATCH', '/admin/authorizations/' + auth, {'granted_by': 'otra-persona'}).status, 404)
        again = self.owner.call('GET', '/admin/authorizations').body
        self.assertEqual(len(again['grants']), len(log['grants']))
        self.assertEqual(len(again['uses']), len(log['uses']))


if __name__ == '__main__':
    unittest.main()
