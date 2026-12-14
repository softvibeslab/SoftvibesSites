"""Real HTTP protection/downloads and private backup restoration."""
import contextlib
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'backend'))
from service import Application
from server import Handler
from test_backend import Client

class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(__file__).resolve().parents[2]
        self.data=Path(self.tmp.name)/'data'
        self.app=Application(self.data,demo=True,project_dir=self.root,env={})

    def test_private_delivery_http_downloads_and_source_denial(self):
        class LocalHandler(Handler): pass
        LocalHandler.app=self.app
        http=ThreadingHTTPServer(('127.0.0.1',0),LocalHandler)
        thread=threading.Thread(target=http.serve_forever,daemon=True);thread.start()
        try:
            base='http://127.0.0.1:'+str(http.server_port)
            def get(path,token=''):
                try:
                    with urlopen(Request(base+path,headers={'Cookie':'qh_session='+token}),timeout=5) as r:
                        return r.status,r.headers.get('Content-Type',''),r.read()
                except HTTPError as e:return e.code,e.headers.get('Content-Type',''),e.read()
            for path in ['/','/licencias/','/menu/','/links/','/informe/']:
                self.assertEqual(get(path)[0],200,path)
            for path in ['/entrega/','/entrega/data/content.xlsx','/media-hub/media/playa-es.pdf']:
                self.assertEqual(get(path)[0],401,path)
            for path in ['/research/sources.json','/app/.local/ACCESOS-LOCALES.txt','/app/backend/service.py']:
                self.assertEqual(get(path)[0],404,path)
            owner=Client(self.app);owner.login('owner')
            for path,magic,mime in [('/entrega/data/content.xlsx',b'PK','spreadsheetml'),('/entrega/pdf/presentacion-ejecutiva.pdf',b'%PDF','application/pdf')]:
                status,content_type,body=get(path,owner.token)
                self.assertEqual(status,200);self.assertTrue(body.startswith(magic));self.assertIn(mime,content_type)
            self.assertEqual(get('/entrega/',owner.token)[0],200)
        finally:
            http.shutdown();http.server_close();thread.join()

    def test_zip_delivery_is_private_for_anonymous_and_customer(self):
        project=Path(self.tmp.name)/'zip-project'
        directory=project/'app/public/entrega/paquetes';directory.mkdir(parents=True)
        (directory/'example.zip').write_bytes(b'PK\x03\x04delivery-fixture')
        app=Application(Path(self.tmp.name)/'zip-data',seed_path=self.root/'app/config/seed.json',demo=True,project_dir=project,env={})
        class ZipHandler(Handler): pass
        ZipHandler.app=app
        http=ThreadingHTTPServer(('127.0.0.1',0),ZipHandler)
        thread=threading.Thread(target=http.serve_forever,daemon=True);thread.start()
        try:
            url='http://127.0.0.1:'+str(http.server_port)+'/entrega/paquetes/example.zip'
            for role,status in [(None,401),('customer',403),('owner',200)]:
                c=Client(app)
                if role:c.login(role)
                request=Request(url,headers={'Cookie':'qh_session='+c.token})
                try:
                    with urlopen(request,timeout=5) as response:
                        self.assertEqual(response.status,status)
                        self.assertTrue(response.read().startswith(b'PK'))
                except HTTPError as e:self.assertEqual(e.code,status)
        finally:
            http.shutdown();http.server_close();thread.join()

    def test_backup_restores_data_and_rejects_recursive_destination(self):
        client=Client(self.app)
        response=client.call('POST','/license-leads',{'name':'Prueba respaldo','email':'backup@example.test','phone':'9840000000','city':'Ciudad ficticia','experience':'operator','timeline':'exploring','budget':'not-defined','consent':True,'marketing':False,'website':'','idempotency_key':'backup-lead-001'})
        self.assertEqual(response.status,201,response.body)
        command=[sys.executable,str(self.root/'scripts/backup.py'),'--data-dir',str(self.data),'--output']
        rejected=subprocess.run(command+[str(self.data/'bad')],capture_output=True,text=True)
        self.assertNotEqual(rejected.returncode,0);self.assertFalse((self.data/'bad').exists())
        output=Path(self.tmp.name)/'restored'
        result=subprocess.run(command+[str(output)],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(result.stdout)['integrity_check'],'ok')
        restored=Application(output,demo=True,project_dir=self.root,env={})
        owner=Client(restored);owner.login('owner')
        self.assertEqual(len(owner.call('GET','/admin/license-leads').body['items']),1)
        self.assertEqual((output/'ACCESOS-LOCALES.txt').stat().st_mode & 0o777,0o600)

if __name__=='__main__':unittest.main()
