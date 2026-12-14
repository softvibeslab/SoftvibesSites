"""Acceptance tests for the two journeys and branch-specific adaptation."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'backend'))
from service import Application
from test_backend import Client
from security import APIError

class QueHuevosTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.project=Path(__file__).resolve().parents[2]
        self.app=Application(self.tmp.name,demo=True,project_dir=self.project,env={})
        self.client=Client(self.app)
        self.owner=Client(self.app);self.owner.login('owner')
    def lead(self, **changes):
        return {'name':'Persona de prueba','email':'pilot@example.test','phone':'9840000000','city':'Ciudad de prueba','experience':'operator','timeline':'exploring','budget':'not-defined','consent':True,'marketing':False,'website':'','idempotency_key':'license-example-001',**changes}
    def test_branch_catalog_and_packaging_do_not_mix(self):
        playa=self.client.call('GET','/bootstrap',q={'branch_id':'playa'}).body
        tulum=self.client.call('GET','/bootstrap',q={'branch_id':'tulum'}).body
        self.assertTrue(all(p['branch_ids']==['playa'] for p in playa['products']))
        self.assertTrue(all(p['branch_ids']==['tulum'] for p in tulum['products']))
        for data,price,pack in [(playa,19000,4000),(tulum,18700,2000)]:
            p=next(x for x in data['products'] if x['name']=='Avocado toast')
            self.assertEqual(p['price_cents'],price)
            quote=self.client.call('POST','/quotes',{'branch_id':data['branch']['id'],'modality':'pickup','items':[{'product_id':p['id'],'quantity':2,'modifiers':[]}]})
            self.assertEqual(quote.status,200,quote.body)
            self.assertEqual(quote.body['packaging_cents'],pack)
            self.assertEqual(quote.body['total_cents'],price*2+pack)
        foreign=self.client.call('POST','/quotes',{'branch_id':'playa','modality':'pickup','items':[{'product_id':tulum['products'][0]['id'],'quantity':1,'modifiers':[]}]})
        self.assertEqual(foreign.status,409)
    def test_license_idempotency_and_consent(self):
        self.assertEqual(self.client.call('POST','/license-leads',self.lead(consent=False)).status,400)
        a=self.client.call('POST','/license-leads',self.lead())
        self.assertEqual(a.status,201,a.body)
        b=self.client.call('POST','/license-leads',self.lead())
        self.assertEqual(b.body['id'],a.body['id'])
        self.assertEqual(self.client.call('POST','/license-leads',self.lead(city='Otra')).status,409)
        items=self.owner.call('GET','/admin/license-leads').body['items']
        self.assertEqual(len(items),1);self.assertFalse(items[0]['data']['marketing'])
        self.assertNotIn('email',a.body)
    def test_license_access_and_optimistic_version(self):
        lead=self.client.call('POST','/license-leads',self.lead()).body
        self.assertEqual(self.client.call('GET','/admin/license-leads').status,401)
        manager=Client(self.app);manager.login('manager')
        self.assertEqual(manager.call('GET','/admin/license-leads').status,403)
        path='/admin/license-leads/'+lead['id']
        self.assertEqual(self.owner.call('PATCH',path,{'status':'meeting','expected_version':1}).status,409)
        self.assertEqual(self.owner.call('PATCH',path,{'status':'reviewing','expected_version':1}).status,200)
        self.assertEqual(self.owner.call('PATCH',path,{'status':'qualified','expected_version':1}).status,409)
        self.assertEqual(self.owner.call('PATCH',path,{'status':'qualified','expected_version':2}).status,200)
    def test_license_rate_and_honeypot(self):
        self.assertEqual(self.client.call('POST','/license-leads',self.lead(website='spam')).status,400)
        for n in range(5):
            r=self.client.call('POST','/license-leads',self.lead(idempotency_key='license-test-'+str(n)))
            self.assertEqual(r.status,201,r.body)
        self.assertEqual(self.client.call('POST','/license-leads',self.lead(idempotency_key='license-test-six')).status,429)
    def test_event_whitelist_and_private_funnels(self):
        self.assertEqual(self.client.call('POST','/events',{'name':'menu_view','branch_id':'playa','email':'no@example.test'}).status,400)
        self.assertEqual(self.client.call('POST','/events',{'name':'invented','branch_id':'playa'}).status,400)
        self.assertEqual(self.client.call('POST','/events',{'name':'menu_view','branch_id':'playa','channel':'local'}).status,200)
        self.assertEqual(self.client.call('GET','/admin/funnels').status,401)
        data=self.owner.call('GET','/admin/funnels').body
        self.assertEqual(data['events'][0]['count'],1)
        self.assertNotIn('email',json.dumps(data))
    def test_demo_starts_without_revenue_or_real_leads(self):
        d=self.owner.call('GET','/admin/dashboard').body
        self.assertEqual(d['kpis']['orders'],0)
        self.assertEqual(self.owner.call('GET','/admin/license-leads').body['items'],[])
        self.assertFalse(self.app.brand['license_capture_approved'])
        for b in self.client.call('GET','/bootstrap').body['branches']:
            self.assertFalse(b['verified']);self.assertEqual(b['delivery_zones'],[])
    def test_brand_branches_are_configured_not_hardcoded(self):
        seed=json.loads((self.project/'app/config/seed.json').read_text())
        seed['branches'][0]['id']='another-location'
        seed['branches']=seed['branches'][:1];seed['products']=[]
        seed_path=Path(self.tmp.name)/'custom.json';seed_path.write_text(json.dumps(seed))
        app=Application(Path(self.tmp.name)/'custom',seed_path,demo=True,project_dir=self.project,env={})
        data=Client(app).call('GET','/bootstrap').body
        self.assertEqual(data['branch']['id'],'another-location')
        self.assertEqual(app.branch_ids,{'another-location'})
    def test_flat_packaging_rejects_negative_values(self):
        branch=json.loads((self.project/'app/config/seed.json').read_text())['branches'][0]
        branch['packaging_flat_cents']=-1
        with self.assertRaises(APIError):self.app.validate_branch(branch)
    def test_shared_sweet_menu_line_requires_dish_selection(self):
        products=self.client.call('GET','/bootstrap',q={'branch_id':'playa'}).body['products']
        product=next(p for p in products if p['name']=='Hot cakes / waffles / pan francés')
        body={'branch_id':'playa','modality':'pickup','items':[{'product_id':product['id'],'quantity':1,'modifiers':[]}]}
        self.assertEqual(self.client.call('POST','/quotes',body).status,400)
        body['items'][0]['modifiers']=['waffles']
        result=self.client.call('POST','/quotes',body)
        self.assertEqual(result.status,200,result.body)
        self.assertEqual(result.body['total_cents'],30200)

if __name__=='__main__':unittest.main()
