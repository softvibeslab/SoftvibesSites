#!/usr/bin/env python3
"""Generate the public, dated brand evidence module from its canonical JSON."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / 'app/config/brand-refresh.json').read_text())
(ROOT / 'app/public/assets/brand-data.js').write_text(
    '// Generated from app/config/brand-refresh.json. Public brand content only.\n'
    + 'export const brandData = ' + json.dumps(data, ensure_ascii=False, indent=2) + ';\n'
)
print('Generated public brand module')
