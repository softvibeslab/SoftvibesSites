#!/usr/bin/env python3
"""Check local references and portable skill metadata without YAML dependencies."""
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote
from framework import ROOT, distribution_files


def main():
    issues = []
    files = distribution_files()
    paths = {p.resolve() for p in files}
    skills = 0
    links = 0
    for path in files:
        if path.suffix != '.md':
            continue
        text = path.read_text(encoding='utf-8')
        relative = path.relative_to(ROOT)
        if path.name == 'SKILL.md' and path.parent.parent.name == 'skills':
            skills += 1
            parts = text.split('---', 2)
            if len(parts) != 3 or parts[0].strip():
                issues.append(f'{relative}: falta frontmatter')
            else:
                fields = dict(re.findall(r'^(name|description):\s*(.+)$', parts[1], re.M))
                name = fields.get('name', '').strip('"\'')
                if name != path.parent.name or not fields.get('description'):
                    issues.append(f'{relative}: metadata inválida')
                if not (path.parent / 'agents/openai.yaml').is_file():
                    issues.append(f'{relative}: falta metadata UI')
        text = re.sub(r'```.*?```', '', text, flags=re.S)
        for target in re.findall(r'\[[^\]\n]+\]\(([^)]+)\)', text):
            target = unquote(target.split('#')[0].strip('<>'))
            if not target or re.match(r'^[a-z]+:', target) or target.startswith('/'):
                continue
            resolved = (path.parent / target).resolve()
            links += 1
            if not resolved.is_relative_to(ROOT) or (resolved not in paths and not resolved.is_dir()):
                issues.append(f'{relative}: referencia no distribuida {target}')
    result = {'ok': not issues, 'skills': skills, 'local_links': links, 'issues': issues}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not issues else 1


if __name__ == '__main__':
    sys.exit(main())
