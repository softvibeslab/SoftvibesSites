#!/usr/bin/env python3
"""Allowlisted portable ZIP, hash manifest, CRC and clean-extraction validation."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile
from check_project import check

ROOT = Path(__file__).resolve().parents[1]
DATE = '2026-12-14'
TOP = {'README.md', 'AGENTS.md', '.gitignore', 'START.command', 'app', 'scripts',
       'docs', 'research', 'media-hub', 'entregables', 'registry', 'factory',
       'assets', 'analisis', 'deploy'}
DENY = {'.local', '__pycache__', '.git', '.venv', 'node_modules', 'backups',
        '.DS_Store', 'ACCESOS-LOCALES.txt'}

def allowed(path):
    parts = path.parts
    if parts[:3] == ('research', 'digital-footprint', 'photography') and (path.suffix == '.html' or path.name.endswith('-text.txt')):
        return False
    return (parts[0] in TOP and not any(p in DENY or p.startswith('.env') for p in parts)
            and path.suffix not in {'.pyc', '.db', '.log', '.zip'}
            and '.sqlite' not in path.name and not path.name.endswith('.pem'))

def build():
    content_check = check(ROOT)
    files = []
    for f in sorted(ROOT.rglob('*')):
        rel = f.relative_to(ROOT)
        if allowed(rel):
            if f.is_symlink(): raise RuntimeError('Symlink not accepted: '+str(rel))
            if f.is_file(): files.append((f, rel))
    manifest = {'date': DATE, 'root': 'que-huevos', 'mode': 'local-demo',
                'files': [{'path': rel.as_posix(), 'size': f.stat().st_size,
                           'sha256': hashlib.sha256(f.read_bytes()).hexdigest()}
                          for f, rel in files]}
    release = ROOT / 'release'; release.mkdir(exist_ok=True)
    target = release / f'que-huevos-piloto-{DATE}.zip'
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f, rel in files:
            info = zipfile.ZipInfo('que-huevos/'+rel.as_posix(), (2026,12,14,12,0,0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o100755 if rel.suffix in {'.sh', '.command'} else 0o100644) << 16
            z.writestr(info, f.read_bytes())
        z.writestr('que-huevos/PACKAGE-MANIFEST.json', json.dumps(manifest, ensure_ascii=False, indent=2)+'\n')
    with tempfile.TemporaryDirectory(prefix='qh-release-check-') as temp:
        with zipfile.ZipFile(target) as z:
            assert z.testzip() is None
            assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist())
            assert all(allowed(Path(n).relative_to('que-huevos')) for n in z.namelist() if not n.endswith('PACKAGE-MANIFEST.json'))
            z.extractall(temp)
        extracted = Path(temp)/'que-huevos'
        for row in manifest['files']:
            assert hashlib.sha256((extracted/row['path']).read_bytes()).hexdigest() == row['sha256']
        check(extracted)
        code = '''import contextlib,json,sys
from pathlib import Path
sys.path.insert(0,'app/backend')
from service import Application
app=Application(Path(sys.argv[1])/'data', demo=True, project_dir=Path.cwd(), env={})
with contextlib.closing(app.storage.connect()) as db:
 counts={t:db.execute('SELECT COUNT(*) FROM '+t).fetchone()[0] for t in ['branches','products','orders','license_leads','media']}
 expected_media=sum(len(item['assets']) for item in json.loads(Path('media-hub/data/manifest.json').read_text())['items'])
 assert counts=={'branches':2,'products':102,'orders':0,'license_leads':0,'media':expected_media},counts
 for row in db.execute('SELECT path FROM media'):assert Path(row[0]).is_file() and Path(row[0]).is_relative_to(Path.cwd())
 assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
print(json.dumps(counts))
'''
        result = subprocess.run([sys.executable, '-c', code, temp], cwd=extracted,
                                env={**os.environ, 'PYTHONDONTWRITEBYTECODE':'1'},
                                capture_output=True, text=True, check=True)
        fresh = json.loads(result.stdout)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix('.zip.sha256').write_text(digest+'  '+target.name+'\n')
    verification = {'zip':target.name, 'date':DATE, 'sha256':digest, 'bytes':target.stat().st_size,
                    'files':len(files)+1, 'crc':'passed', 'manifest_hashes':'passed',
                    'clean_extraction':fresh, 'content_check':content_check,
                    'excluded':['runtime databases','local credentials','uploads in .local', 'caches','environment secrets'],
                    'publishes_on_execution':False}
    (release/'verification.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(verification, ensure_ascii=False))

if __name__ == '__main__': build()
