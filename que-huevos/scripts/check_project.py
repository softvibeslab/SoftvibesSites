#!/usr/bin/env python3
"""Validate the delivery's local references and evidence, without network access."""
import csv
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

def check(root=ROOT):
    def read(path):
        return json.loads((root / path).read_text())
    seed = read('app/config/seed.json')
    sources = read('research/sources.json')['sources']
    source_ids = {s['id'] for s in sources}
    products = seed['products']
    assert len(products) == len({p['id'] for p in products}) == 102
    assert len(sources) == len(source_ids) == 13
    assert {b['id'] for b in seed['branches']} == {'playa', 'tulum'}
    assert seed['brand']['priorities'] == ['restaurant', 'licenses']
    assert seed['brand']['license_capture_approved'] is False
    for p in products:
        assert p['source_id'] in source_ids
        assert len(p['branch_ids']) == 1
        assert isinstance(p['price_cents'], int) and p['price_cents'] > 0
        assert not p['price_verified']
    items = read('registry/artifacts.json')['items']
    assert len(items) == len({x['family_id'] for x in items}) == 33
    for x in items:
        assert (root / x['path']).exists(), x['path']
    for x in read('registry/workflow-run.json')['steps']:
        assert (root / x['evidence']).exists(), x['evidence']
    assert len(list((root / 'docs/specs').glob('SPEC-*.md'))) == 10
    for item in read('media-hub/data/manifest.json')['items']:
        for asset in item['assets']:
            f = root / 'media-hub' / asset['local_path']
            assert hashlib.sha256(f.read_bytes()).hexdigest() == asset['sha256']
    with (root / 'factory/content.csv').open() as f:
        assert len(list(csv.DictReader(f))) == 16
    assert len(list((root / 'app/public/entrega/pdf').glob('*.pdf'))) == 3

    class Links(HTMLParser):
        def __init__(self):
            super().__init__(); self.links = []
        def handle_starttag(self, tag, attrs):
            for k, v in attrs:
                if k in ('href', 'src') and v:
                    self.links.append(v)
    checked = 0
    routes = {'/', '/admin/', '/licencias/', '/links/', '/menu/', '/club/',
              '/checkout/', '/pedido/', '/cuenta/', '/reparto/', '/experiencia/',
              '/privacidad/', '/terminos/'}
    for html in (root / 'app/public/entrega').rglob('*.html'):
        parser = Links(); parser.feed(html.read_text())
        for link in parser.links:
            u = urlsplit(link)
            if u.scheme or u.netloc or not u.path or u.path in routes:
                continue
            path = unquote(u.path)
            if path.startswith(('/media-hub/', '/analisis/')):
                dest = root / path.lstrip('/')
            elif path.startswith('/'):
                dest = root / 'app/public' / path.lstrip('/')
            else:
                dest = html.parent / path
            if dest.is_dir(): dest = dest / 'index.html'
            assert dest.is_file(), f'{html.name}: {link}'
            checked += 1
    return {'products': 102, 'branches': 2, 'sources': 13, 'specs': 10,
            'artifact_families': 33, 'editorial_rows': 16, 'pdf_decks': 3,
            'portal_links_checked': checked, 'status': 'passed'}

if __name__ == '__main__':
    print(json.dumps(check(), ensure_ascii=False))
