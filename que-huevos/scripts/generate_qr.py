#!/usr/bin/env python3
"""Build QR assets. This optional build tool uses qrcode; runtime does not."""
import argparse,json
from pathlib import Path
from urllib.parse import urlparse
import qrcode
from qrcode.image.svg import SvgPathImage
p=argparse.ArgumentParser();p.add_argument('--base-url',default='http://127.0.0.1:8108');args=p.parse_args()
url=args.base_url.rstrip('/');parsed=urlparse(url)
if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username or parsed.query or parsed.fragment or parsed.path:
    p.error('Use an HTTP(S) origin without path, credentials, query or fragment.')
root=Path(__file__).resolve().parents[1];out=root/'app/public/assets/qr';out.mkdir(parents=True,exist_ok=True)
targets={'playa':'/menu/?branch=playa','tulum':'/menu/?branch=tulum','licencias':'/licencias/','links':'/links/'}
for name,path in targets.items():
    qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=8,border=4);qr.add_data(url+path);qr.make(fit=True)
    qr.make_image(image_factory=SvgPathImage).save(out/(name+'.svg'))
(out/'destinos.json').write_text(json.dumps({'base_url':url,'scope':'local-preview' if parsed.hostname in ('127.0.0.1','localhost') else 'requires-release-approval','targets':{k:url+v for k,v in targets.items()}},indent=2)+'\n')
print('4 QR generated; validate destinations before printing.')
