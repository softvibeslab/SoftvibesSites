#!/usr/bin/env python3
"""Private SQLite snapshot into a new directory. Never included in release."""
import argparse,contextlib,json,os,shutil,sqlite3
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--data-dir',required=True);p.add_argument('--output',required=True);a=p.parse_args()
src=Path(a.data_dir).resolve();out=Path(a.output).resolve()
files=sorted(path for path in src.glob('*.sqlite3') if path.is_file())
if len(files)!=1:p.error('Se esperaba una base SQLite en el directorio de datos.')
dbfile=files[0]
root=Path(__file__).resolve().parents[1]
if out.is_relative_to(root/'app/public'):p.error('Backups cannot be public.')
if out.is_relative_to(src):p.error('Backup output must be outside the source data directory.')
if out.exists():p.error('Output must be a new private directory.')
out.mkdir(parents=True,mode=0o700);os.chmod(out,0o700)
with contextlib.closing(sqlite3.connect('file:'+str(dbfile)+'?mode=ro',uri=True)) as source,contextlib.closing(sqlite3.connect(out/dbfile.name)) as target:
    source.backup(target)
    integrity=target.execute('PRAGMA integrity_check').fetchone()[0]
    if integrity!='ok':raise RuntimeError(integrity)
    counts={t:target.execute('SELECT COUNT(*) FROM '+t).fetchone()[0] for t in ['orders','license_leads','users','content_versions']}
for name in ['uploads','ACCESOS-LOCALES.txt']:
    item=src/name
    if item.is_symlink():raise RuntimeError('Symlink not accepted')
    if item.is_dir():shutil.copytree(item,out/name)
    elif item.is_file():shutil.copyfile(item,out/name)
for path in out.rglob('*'):os.chmod(path,0o700 if path.is_dir() else 0o600)
(out/'backup-manifest.json').write_text(json.dumps({'integrity_check':integrity,'counts':counts,'private':True,'media_originals_included':False},indent=2)+'\n');os.chmod(out/'backup-manifest.json',0o600)
print(json.dumps({'integrity_check':integrity,'counts':counts,'private_backup':True}))
