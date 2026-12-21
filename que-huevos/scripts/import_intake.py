#!/usr/bin/env python3
"""Vista previa y aplicación del intake CSV. Por defecto no escribe nada."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app' / 'backend'))
import intake


def main(argv=None):
    parser = argparse.ArgumentParser(description='Importa el intake de un restaurante. El default es dry-run.')
    parser.add_argument('--intake', help='Carpeta con negocio.csv, branding.csv, sedes.csv, categorias.csv y productos.csv')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='Solo valida y muestra el reporte')
    mode.add_argument('--apply', action='store_true', help='Escribe seed.json si hay una autorización sin usar')
    parser.add_argument('--output', help='Ruta del seed.json a escribir con --apply')
    parser.add_argument('--report', help='Si se indica, guarda el reporte JSON en esta ruta')
    parser.add_argument('--grant', action='store_true', help='Agrega una autorización a la bitácora')
    parser.add_argument('--authorizations', help='Bitácora JSONL append-only')
    parser.add_argument('--authorization-id')
    parser.add_argument('--action', default='import_production')
    parser.add_argument('--destination', default='intake')
    parser.add_argument('--granted-by')
    parser.add_argument('--note', default='')
    args = parser.parse_args(argv)
    if args.grant:
        if not args.authorizations or not args.granted_by or args.action not in intake.SENSITIVE_ACTIONS or not args.destination:
            print(json.dumps({'ok': False, 'errors': [{'message': 'grant requiere bitácora, acción válida, destino y quién aprueba'}]}, ensure_ascii=False))
            return 1
        record = intake.append_authorization(args.authorizations, {
            'kind': 'grant', 'id': intake.new_id('auth_'), 'action': args.action,
            'destination': args.destination, 'granted_by': args.granted_by,
            'at': intake.stamp(), 'note': args.note,
        })
        print(json.dumps({'ok': True, 'authorization': record}, ensure_ascii=False))
        return 0
    if not args.intake:
        parser.error('indica --intake')
    report = intake.preview(args.intake)
    if args.report:
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if not args.apply:
        print(json.dumps({key: report[key] for key in ('mode', 'ok', 'wrote', 'counts', 'errors', 'warnings', 'prices_unverified')}, ensure_ascii=False, indent=2))
        return 0 if report['ok'] else 1
    if not report['ok']:
        print(json.dumps({'ok': False, 'wrote': False, 'errors': report['errors'], 'warnings': report['warnings']}, ensure_ascii=False, indent=2))
        return 1
    if not args.output or not args.authorizations or not args.authorization_id:
        print(json.dumps({'ok': False, 'wrote': False, 'errors': [{'message': 'apply requiere --output, --authorizations y --authorization-id'}]}, ensure_ascii=False))
        return 1
    records = intake.read_authorizations(args.authorizations)
    problem = intake.grant_problem(records, args.authorization_id, 'import_production', args.destination)
    if problem:
        print(json.dumps({'ok': False, 'wrote': False, 'errors': [{'message': problem}]}, ensure_ascii=False))
        return 1
    output = Path(args.output)
    if output.exists():
        print(json.dumps({'ok': False, 'wrote': False, 'errors': [{'message': 'El seed de salida ya existe; elige una ruta nueva'}]}, ensure_ascii=False))
        return 1
    bundle = report['bundle']
    seed = {
        'schema_version': 'intake-1',
        'brand': {
            'name': bundle['branding'].get('name') or bundle['business'].get('name'),
            'slug': bundle['business'].get('slug'),
            'currency': bundle['business'].get('currency') or 'MXN',
            'timezone': bundle['business'].get('timezone'),
            'menu_scope': bundle['business'].get('menu_scope'),
            'license_capture_approved': False,
        },
        'branches': bundle['branches'],
        'categories': bundle['categories'],
        'products': bundle['products'],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(seed, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    intake.append_authorization(args.authorizations, {
        'kind': 'use', 'id': intake.new_id('use_'), 'authorization_id': args.authorization_id,
        'action': 'import_production', 'destination': args.destination,
        'used_by': next(row['granted_by'] for row in records if row.get('id') == args.authorization_id),
        'at': intake.stamp(), 'result': 'seed', 'output': output.name,
    })
    print(json.dumps({'ok': True, 'wrote': True, 'output': str(output), 'counts': report['counts'], 'prices_unverified': report['prices_unverified']}, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
