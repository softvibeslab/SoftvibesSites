"""Starter de gastronomía y expediente de onboarding."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import framework as fw


class OnboardingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='gastronomy-test-')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

    def test_catalog_lists_gastronomy_starter(self):
        catalog = fw.read_json(ROOT / 'registry/catalog.json')
        ids = [item['id'] for item in catalog['starters']]
        self.assertIn('gastronomy', ids)
        self.assertIn('gastronomy', fw.starter_ids())

    def test_init_creates_a_restaurant_expediente(self):
        target = fw.init_project(ROOT / 'examples/restaurant/project.json', self.base / 'casa-demo')
        project, _sources, rows = fw.load_project(target)
        self.assertEqual(project['starter'], 'gastronomy')
        self.assertEqual(project['brand']['name'], 'Casa Demo')
        self.assertGreater(len(rows), 0)
        brand = json.loads((target / 'brand.json').read_text(encoding='utf-8'))
        self.assertEqual(brand['name'], 'Casa Demo')
        self.assertEqual(brand['colors']['sun'], '#8a4b2f')
        self.assertNotIn('Qué Huevos', json.dumps(brand, ensure_ascii=False))
        onboarding = json.loads((target / 'onboarding.json').read_text(encoding='utf-8'))
        self.assertEqual(onboarding['phase'], 'F0')
        self.assertEqual([item['id'] for item in onboarding['phases']], [phase for phase, _name in fw.ONBOARDING_PHASES])
        self.assertEqual(set(onboarding['gates']), {'G1', 'G2', 'G3', 'G4', 'G5', 'G6'})
        self.assertTrue(all(gate['status'] == 'pending' and gate['approver'] for gate in onboarding['gates'].values()))
        self.assertTrue((target / 'intake/productos.csv').is_file())
        self.assertTrue((target / 'intake/ejemplo/productos.csv').is_file())
        page = (target / 'site/index.html').read_text(encoding='utf-8')
        self.assertIn('Casa Demo', page)
        self.assertIn('noindex,nofollow', page)
        self.assertNotIn('Qué Huevos', page)

    def test_onboarding_schema_rejects_an_unknown_phase(self):
        data = fw.default_onboarding('casa-demo')
        self.assertEqual(fw.check_onboarding(data), [])
        data['phase'] = 'F9'
        errors = fw.check_onboarding(data)
        self.assertTrue(errors)


if __name__ == '__main__':
    unittest.main()
