"""Meaningful integration tests against SQLite transactions and the real HTTP adapter."""
import base64
from concurrent.futures import ThreadPoolExecutor
import hashlib
import hmac
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import struct
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from urllib.parse import parse_qs, urlparse
import zlib

BACKEND = Path(__file__).resolve().parents[1] / 'backend'
sys.path.insert(0, str(BACKEND))
from service import Application, normalize_base_url, sniff_media
from security import APIError, now
from server import Handler, configured_base_url, request_client_ip

class Client:
    def __init__(self, app):
        self.app, self.token, self.csrf = app, '', ''
        self.call('GET', '/session')
    def call(self, method, path, body=None, q=None, headers=None, raw=b''):
        response = self.app.request(method, path, q, body, self.token, self.csrf, headers or {}, raw)
        if response.headers.get('Set-Cookie'):
            self.token = response.headers['Set-Cookie'].split(';')[0].split('=',1)[1]
        if isinstance(response.body, dict) and response.body.get('csrf_token'):
            self.csrf = response.body['csrf_token']
        return response
    def login(self, role):
        lines = (self.app.storage.directory / 'ACCESOS-LOCALES.txt').read_text().splitlines()
        line = next(line for line in lines if line.startswith(role + ':'))
        mail, password = line.split(': ',1)[1].split(' | ')
        response = self.call('POST','/auth/login', {'email':mail,'password':password})
        assert response.status == 200, response.body
        return response.body['user']

class BackendTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = tempfile.TemporaryDirectory()
        cls.project = Path(cls.base.name)
        (cls.project/'app/public/assets').mkdir(parents=True)
        (cls.project/'app/public/index.html').write_text('<html>QH test</html>')
        (cls.project/'app/public/assets/test.css').write_text('body{}')
        (cls.project/'analisis').mkdir()
        (cls.project/'analisis/index.html').write_text('<html>private report</html>')
        branches=[]
        for bid,zone in [('playa','America/Cancun'),('tulum','America/Cancun'),('test-east','America/Cancun'),('test-west','America/Mexico_City')]:
            branches.append({'id':bid,'name':bid,'status':'unverified','ordering_enabled':bid!='tulum','paused':False,'verified':False,'requires_verification_in_demo':bid=='tulum','timezone':zone,
                'whatsapp':'529840000000' if bid=='playa' else None,'capacity_per_slot':12,
                'hours':{day:[['00:00','23:59']] for day in ['mon','tue','wed','thu','fri','sat','sun']},
                'delivery_zones':[{'id':'demo','name':'Demo','postal_codes':['77710'],'fee_cents':3500,'minimum_cents':10000}],
                'operator_id':'operator-pending-'+bid})
        cls.seed={'branches':branches,'categories':[{'id':'waffles','name':'Waffles'}],
            'products':[{'id':'waffle','category_id':'waffles','name':'Waffle','price_cents':20000,'packaging_cents':1000,'available':True,'stock':40,'price_verified':False,'modifiers':[]},
                {'id':'custom','category_id':'waffles','name':'Custom','price_cents':10000,'available':True,'stock':40,'modifiers':[{'id':'flavor','name':'Sabor','required':True,'min':1,'max':1,'options':[{'id':'choc','name':'Chocolate','price_cents':500},{'id':'berry','name':'Berries','price_cents':1000}]}]}],
            'content':{'es':{'hero_title':'Original','hero_subtitle':'QH','hero_image':'','gallery':[],'sections':{}},'en':{'hero_title':'Original'}},
            'loyalty':{'earn_every_cents':1000,'point_value_cents':100,'max_discount_percent':20,'approved':False,'rewards':[]}}
        cls.seed_path=cls.project/'seed.json'
        cls.seed_path.write_text(json.dumps(cls.seed))
    @classmethod
    def tearDownClass(cls):
        cls.base.cleanup()
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app=Application(self.tmp.name,self.seed_path,demo=True,project_dir=self.project,env={'STRIPE_WEBHOOK_SECRET':'whsec_test'})
        self.client=Client(self.app)
        self.admin=Client(self.app); self.admin.login('owner')
    def quote(self, client=None, branch='playa', product='waffle', **kwargs):
        client=client or self.client
        response=client.call('POST','/quotes',{'branch_id':branch,'modality':'pickup','items':[{'product_id':product,'quantity':1,'modifiers':[]}],**kwargs})
        self.assertEqual(response.status,200,response.body)
        return response.body
    def order(self, client=None, branch='playa', method='cash', quote=None, key=None):
        client=client or self.client
        quote=quote or self.quote(client,branch)
        body={'quote_id':quote['id'],'customer':{'name':'Test Client','phone':'9841234567','email':'guest@example.test'},'payment_method':method,'consent_privacy':True,'idempotency_key':key or 'order-'+str(time.time_ns())}
        response=client.call('POST','/orders',body)
        self.assertIn(response.status,(200,201),response.body)
        return response.body['order'],body
    def pay(self, order, amount=None, key='cash-key'):
        response=self.admin.call('POST','/admin/orders/'+order['id']+'/payment',{'amount_cents':amount or order['total_cents'],'method':'cash','idempotency_key':key})
        self.assertEqual(response.status,200,response.body)
        return response.body['order']
    def complete(self, order):
        for status in ['accepted','preparing','ready','collected']:
            response=self.admin.call('POST','/admin/orders/'+order['id']+'/status',{'status':status})
            self.assertEqual(response.status,200,response.body)
        return response.body['order']
    def register(self, client=None, mail='customer@example.test'):
        client=client or self.client
        result=client.call('POST','/auth/register',{'name':'Member','email':mail,'password':'LongTestPassword123!','marketing_consent':False})
        self.assertEqual(result.status,200,result.body)
        return result.body['user']
    def refund(self, order, amount, key):
        result=self.admin.call('POST','/admin/orders/'+order['id']+'/refund',{'amount_cents':amount,'reason':'Test refund','idempotency_key':key})
        self.assertEqual(result.status,200,result.body)
        return result.body
    def authorize(self, action, destination, client=None):
        client = client or self.admin
        response = client.call('POST', '/admin/authorizations', {
            'action': action, 'destination': destination, 'granted_by': 'owner-de-prueba', 'note': 'prueba'})
        self.assertEqual(response.status, 201, response.body)
        return response.body['id']

    def test_price_tampering_and_modifiers(self):
        invalid=self.client.call('POST','/quotes',{'branch_id':'playa','modality':'pickup','items':[{'product_id':'waffle','quantity':1,'price_cents':1}]})
        self.assertEqual(invalid.status,400)
        for options in ([],['choc','berry'],['unknown'],['choc','choc']):
            result=self.client.call('POST','/quotes',{'branch_id':'playa','modality':'pickup','items':[{'product_id':'custom','quantity':1,'modifiers':options}]})
            self.assertEqual(result.status,400)
        quote=self.quote(items=[{'product_id':'custom','quantity':2,'modifiers':['berry']}])
        self.assertEqual(quote['total_cents'],22000)
        self.assertEqual(self.quote()['total_cents'],21000)

    def test_idempotency_snapshot_and_quote_invalidation(self):
        quote=self.quote(); order,body=self.order(quote=quote,key='same-order-key')
        again=self.client.call('POST','/orders',body)
        self.assertEqual(again.body['order']['id'],order['id'])
        conflict=self.client.call('POST','/orders',{**body,'notes':'changed'})
        self.assertEqual(conflict.status,409)
        quote2=self.quote()
        self.assertEqual(self.admin.call('PATCH','/admin/offers/playa/waffle',{'price_cents':25000}).status,200)
        stale=self.client.call('POST','/orders',{**body,'quote_id':quote2['id'],'idempotency_key':'new-order-key'})
        self.assertEqual(stale.status,409)
        tracked=self.client.call('GET','/orders/'+order['token']).body['order']
        self.assertEqual(tracked['total_cents'],21000)

    def test_concurrent_last_stock_atomic(self):
        self.admin.call('PATCH','/admin/offers/playa/waffle',{'stock':1})
        a,b=Client(self.app),Client(self.app)
        quotes=[self.quote(a),self.quote(b)]
        def buy(pair):
            client,quote=pair
            return client.call('POST','/orders',{'quote_id':quote['id'],'customer':{'name':'Test','phone':'9841234567'},'payment_method':'cash','consent_privacy':True,'idempotency_key':'stock-last-key'}).status
        with ThreadPoolExecutor(2) as pool:
            result=list(pool.map(buy,zip((a,b),quotes)))
        self.assertEqual(sorted(result),[201,409])
        with self.app.storage.transaction() as db:
            self.assertEqual(db.execute("SELECT stock FROM offers WHERE branch_id='playa' AND product_id='waffle'").fetchone()['stock'],0)

    def test_capacity_and_delivery_cp(self):
        self.admin.call('PATCH','/admin/branches/playa',{'capacity_per_slot':1})
        a,b=Client(self.app),Client(self.app)
        q1,q2=self.quote(a),self.quote(b)
        self.assertEqual(q1['slot_id'],q2['slot_id'])
        self.order(a,quote=q1)
        response=b.call('POST','/orders',{'quote_id':q2['id'],'customer':{'name':'Other','phone':'9841234567'},'payment_method':'cash','consent_privacy':True,'idempotency_key':'capacity-key'})
        self.assertEqual(response.status,409)
        invalid=self.client.call('POST','/quotes',{'branch_id':'playa','modality':'delivery','items':[{'product_id':'waffle','quantity':1}], 'address':{'postal_code':'99999','line1':'Test'}})
        self.assertEqual(invalid.status,409)
        quote=self.quote(modality='delivery',address={'postal_code':'77710','line1':'Street','reference':'Door'})
        self.assertEqual(quote['total_cents'],24500)
        self.assertEqual(quote['delivery_cents'],3500)
        self.assertEqual(self.client.call('GET','/slots',q={'branch_id':'tulum'}).body['items'],[])

    def test_csrf_origin_session_and_scope(self):
        self.assertEqual(self.app.request('POST','/quotes',body={},session_token=self.client.token).status,403)
        self.assertEqual(self.client.call('POST','/auth/logout',{},headers={'origin':'https://evil.test'}).status,403)
        manager=Client(self.app);manager.login('manager')
        order,_=self.order(branch='test-west')
        self.assertEqual(manager.call('GET','/admin/orders/'+order['id']).status,403)
        self.assertEqual(manager.call('PATCH','/admin/offers/test-west/waffle',{'stock':1}).status,403)
        self.assertEqual(manager.call('POST','/admin/users',{'role':'owner'}).status,403)
        self.assertEqual(manager.call('GET','/cms/content',q={'scope':'global'}).status,403)
        old=manager.token;manager.call('POST','/auth/logout',{})
        self.assertIsNone(self.app.current_user(old))
        with self.app.storage.transaction() as db:
            self.assertFalse(db.execute('SELECT 1 FROM sessions WHERE token_hash=?',(self.client.token,)).fetchone())
            self.assertTrue(db.execute('SELECT password_hash FROM users LIMIT 1').fetchone()['password_hash'].startswith('pbkdf2_sha256$'))

    def test_cms_draft_review_publish_restore_cas(self):
        state=self.admin.call('GET','/cms/content',q={'scope':'global'}).body
        original=state['published']['id']
        saved=self.admin.call('PUT','/cms/content',{'scope':'global','lang':'es','expected_version':state['draft']['version'],'data':{'hero_title':'New'}})
        self.assertEqual(saved.status,200,saved.body)
        self.assertEqual(self.client.call('GET','/bootstrap').body['content']['hero_title'],'Original')
        self.assertEqual(self.admin.call('PUT','/cms/content',{'scope':'global','lang':'es','expected_version':1,'data':{'hero_title':'Lost'}}).status,409)
        version=saved.body['draft']['version']
        self.assertEqual(self.admin.call('POST','/cms/publish',{'scope':'global','lang':'es','expected_version':version}).status,409)
        review=self.admin.call('POST','/cms/submit',{'scope':'global','lang':'es','expected_version':version})
        published=self.admin.call('POST','/cms/publish',{'scope':'global','lang':'es','expected_version':review.body['draft']['version'],'authorization_id':self.authorize('publish','cms:global:es')})
        self.assertEqual(published.status,200,published.body)
        self.assertEqual(self.client.call('GET','/bootstrap').body['content']['hero_title'],'New')
        restored=self.admin.call('POST','/cms/restore',{'scope':'global','lang':'es','version_id':original,'expected_version':published.body['draft']['version']})
        self.assertEqual(restored.body['draft']['data']['hero_title'],'Original')
        self.assertEqual(self.client.call('GET','/bootstrap').body['content']['hero_title'],'New')
        editor=Client(self.app);editor.login('editor')
        self.assertEqual(editor.call('POST','/cms/publish',{'scope':'playa','lang':'es','expected_version':0}).status,403)

    def test_loyalty_both_event_orders_partial_refund_and_repeat(self):
        self.register()
        order,_=self.order();self.pay(order)
        self.assertEqual(self.client.call('GET','/club').body['balance'],0)
        self.complete(order)
        self.assertEqual(self.client.call('GET','/club').body['balance'],20)
        result=self.refund(order,10500,'refund-half')
        self.assertEqual(result['order']['payment_status'],'partially_refunded')
        self.assertEqual(self.client.call('GET','/club').body['balance'],10)
        self.refund(order,10500,'refund-half')
        self.assertEqual(self.client.call('GET','/club').body['balance'],10)
        self.refund(order,10500,'refund-rest')
        self.assertEqual(self.client.call('GET','/club').body['balance'],0)
        order2,_=self.order();self.complete(order2)
        self.assertEqual(self.client.call('GET','/club').body['balance'],0)
        self.pay(order2)
        self.assertEqual(self.client.call('GET','/club').body['balance'],20)
        self.pay(order2)
        self.assertEqual(self.client.call('GET','/club').body['balance'],20)
        with self.app.storage.transaction() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) n FROM events WHERE name='purchase' AND order_id=?",(order2['id'],)).fetchone()['n'],1)

    def test_redemption_concurrent_and_cancel_restore(self):
        self.register();earned,_=self.order();self.pay(earned);self.complete(earned)
        q1=self.quote(redeem_points=20);q2=self.quote(redeem_points=20)
        first,_=self.order(quote=q1)
        with self.app.storage.transaction() as db:
            stock=db.execute("SELECT stock FROM offers WHERE branch_id='playa' AND product_id='waffle'").fetchone()['stock']
        result=self.client.call('POST','/orders',{'quote_id':q2['id'],'customer':{'name':'Test','phone':'9841234567'},'payment_method':'cash','consent_privacy':True,'idempotency_key':'double-spend'})
        self.assertEqual(result.status,409)
        with self.app.storage.transaction() as db:
            self.assertEqual(db.execute("SELECT stock FROM offers WHERE branch_id='playa' AND product_id='waffle'").fetchone()['stock'],stock)
        cancelled=self.admin.call('POST','/admin/orders/'+first['id']+'/status',{'status':'cancelled','reason':'Test cancellation'})
        self.assertEqual(cancelled.status,200)
        self.assertEqual(self.client.call('GET','/club').body['balance'],20)

    def test_expiration_and_late_payment_never_fulfills(self):
        order,_=self.order(method='stripe')
        with self.app.storage.transaction() as db:
            db.execute('UPDATE orders SET reservation_expires_at=? WHERE id=?',(time.time()-10,order['id']))
        tracked=self.client.call('GET','/orders/'+order['token']).body['order']
        self.assertEqual(tracked['status'],'expired')
        with self.app.storage.transaction() as db:
            self.assertEqual(db.execute("SELECT stock FROM offers WHERE branch_id='playa' AND product_id='waffle'").fetchone()['stock'],40)
        paid=self.client.call('POST','/demo-payments/'+order['token'],{'result':'paid'})
        self.assertEqual(paid.status,200,paid.body)
        self.assertEqual(paid.body['order']['payment_status'],'paid_review')
        self.assertEqual(paid.body['order']['status'],'expired')
        self.assertEqual(self.admin.call('POST','/admin/orders/'+order['id']+'/status',{'status':'accepted'}).status,409)

    def signed_event(self,event,stamp=None):
        raw=json.dumps(event,separators=(',',':')).encode();stamp=stamp or int(time.time())
        sig=hmac.new(b'whsec_test',str(stamp).encode()+b'.'+raw,hashlib.sha256).hexdigest()
        return self.app.request('POST','/webhooks/stripe',raw=raw,headers={'Stripe-Signature':f't={stamp},v1={sig}'})
    def stripe_order_event(self):
        order,_=self.order(method='stripe')
        with self.app.storage.transaction() as db:
            db.execute('UPDATE orders SET stripe_checkout_id=? WHERE id=?',('cs_test_session',order['id']))
        event={'id':'evt_test','type':'checkout.session.completed','livemode':False,'data':{'object':{'id':'cs_test_session','metadata':{'order_id':order['id']},'client_reference_id':order['id'],'amount_total':order['total_cents'],'currency':'mxn','payment_status':'paid','payment_intent':'pi_test'}}}
        return order,event
    def test_stripe_signature_amount_currency_account_dedupe(self):
        order,event=self.stripe_order_event()
        self.assertEqual(self.signed_event(event,int(time.time())-500).status,400)
        self.assertEqual(self.app.request('POST','/webhooks/stripe',raw=json.dumps(event).encode(),headers={'Stripe-Signature':'t=1,v1=bad'}).status,400)
        for key,value in [('amount_total',1),('currency','usd'),('client_reference_id','wrong')]:
            bad=json.loads(json.dumps(event));bad['data']['object'][key]=value
            self.assertEqual(self.signed_event(bad).status,400)
        self.assertEqual(self.signed_event({**event,'account':'acct_other'}).status,400)
        self.assertEqual(self.signed_event(event).status,200)
        duplicate=self.signed_event(event);self.assertTrue(duplicate.body['duplicate'])
        self.assertEqual(self.signed_event({**event,'id':'evt_same_checkout_other_event'}).status,200)
        tracked=self.client.call('GET','/orders/'+order['token']).body['order']
        self.assertEqual(tracked['paid_cents'],order['total_cents'])
        changed=json.loads(json.dumps(event));changed['data']['object']['currency']='usd'
        self.assertEqual(self.signed_event(changed).status,409)
        with self.app.storage.transaction() as db:
            self.assertEqual(db.execute("SELECT COUNT(*) n FROM events WHERE name='purchase'").fetchone()['n'],1)

    def test_stripe_refund_event_and_refund_before_fulfillment(self):
        self.register();order,event=self.stripe_order_event();self.signed_event(event)
        refund={'id':'evt_refund','type':'refund.updated','livemode':False,'data':{'object':{'id':'re_test','payment_intent':'pi_test','currency':'mxn','amount':10500,'status':'succeeded'}}}
        self.assertEqual(self.signed_event(refund).status,200)
        self.assertEqual(self.signed_event(refund).status,200)
        self.complete(order)
        self.assertEqual(self.client.call('GET','/club').body['balance'],10)
        self.assertEqual(self.client.call('GET','/orders/'+order['token']).body['order']['refunded_cents'],10500)

    def test_role_minimization_driver_assignment_and_transitions(self):
        order,_=self.order();kitchen=Client(self.app);kitchen.login('kitchen')
        self.assertEqual(kitchen.call('POST','/admin/orders/'+order['id']+'/status',{'status':'accepted'}).status,403)
        self.assertEqual(self.admin.call('POST','/admin/orders/'+order['id']+'/status',{'status':'delivered'}).status,409)
        detail=kitchen.call('GET','/admin/orders/'+order['id']).body['order']
        self.assertNotIn('address',detail);self.assertNotIn('phone',detail['customer']);self.assertNotIn('token',detail)
        quote=self.quote(modality='delivery',address={'postal_code':'77710','line1':'Private address'})
        delivery,_=self.order(quote=quote)
        driver=Client(self.app);user=driver.login('driver')
        self.assertEqual(driver.call('GET','/admin/orders/'+delivery['id']).status,403)
        self.assertEqual(self.admin.call('POST','/admin/orders/'+delivery['id']+'/assign',{'driver_id':user['id']}).status,200)
        self.assertEqual(driver.call('GET','/admin/orders/'+delivery['id']).body['order']['address']['line1'],'Private address')

    def test_surveys_kpi_math_no_pii_and_timezone(self):
        for nps,csat in [(10,5),(6,3),(8,4)]:
            order,_=self.order();self.pay(order);self.complete(order)
            response=self.client.call('POST','/surveys',{'order_token':order['token'],'nps':nps,'csat':csat,'comment':'Feedback'})
            self.assertEqual(response.status,201,response.body)
            self.assertEqual(self.client.call('POST','/surveys',{'order_token':order['token'],'nps':10,'csat':5}).status,409)
        dashboard=self.admin.call('GET','/admin/dashboard',q={'branch_id':'playa'}).body
        self.assertEqual(dashboard['kpis']['nps'],0)
        self.assertEqual(dashboard['kpis']['csat'],66.67)
        self.assertEqual(dashboard['kpis']['net_revenue_cents'],60000)
        self.assertEqual(dashboard['kpis']['average_ticket_cents'],20000)
        self.assertEqual(dashboard['period_timezone'],'America/Cancun')
        self.assertEqual(self.admin.call('GET','/admin/dashboard').body['period_timezone'],'UTC')
        public=self.client.call('GET','/orders/'+order['token']).body
        self.assertNotIn('Private',json.dumps(public));self.assertNotIn('phone',public['order']);self.assertNotIn('customer',public['order'])
        with self.app.storage.transaction() as db:
            all_events=json.dumps([dict(r) for r in db.execute('SELECT * FROM events')])
            self.assertNotIn('9841234567',all_events);self.assertNotIn('guest@example.test',all_events)
        start,end=self.app.date_bounds({'from':'2026-12-08','to':'2026-12-08'},'America/Cancun')
        self.assertEqual(start,'2026-12-08T05:00:00Z');self.assertEqual(end,'2026-12-09T05:00:00Z')

    def png(self):
        def chunk(kind,data):
            return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
        return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b'\0\0\0\0'))+chunk(b'IEND',b'')
    def test_upload_structure_rights_and_publication(self):
        for payload,mime in [(b'<svg onload="alert(1)"></svg>','image/svg+xml'),(b'<html>bad</html>','image/png'),(self.png()+b'<script>bad</script>','image/png')]:
            response=self.admin.call('POST','/cms/media',{'filename':'x.png','mime':mime,'upload_base64':base64.b64encode(payload).decode(),'alt':'Test'})
            self.assertEqual(response.status,400)
        response=self.admin.call('POST','/cms/media',{'filename':'x.png','mime':'image/png','upload_base64':base64.b64encode(self.png()).decode(),'alt':'Photo'})
        self.assertEqual(response.status,201,response.body)
        media=response.body['media']
        with self.assertRaises(APIError):self.app.media_file(media['id'],'')
        self.assertEqual(self.admin.call('PATCH','/cms/media/'+media['id'],{'rights_status':'approved'}).status,400)
        approved=self.admin.call('PATCH','/cms/media/'+media['id'],{'rights_status':'approved','rights_note':'Authorized test fixture','author':'Test Author','source_url':'https://example.test/owned'})
        self.assertEqual(approved.status,200)
        draft=self.admin.call('PUT','/cms/content',{'scope':'global','lang':'es','expected_version':1,'data':{'hero_title':'Photo','hero_image':media['url']}})
        review=self.admin.call('POST','/cms/submit',{'scope':'global','lang':'es','expected_version':draft.body['draft']['version']})
        published=self.admin.call('POST','/cms/publish',{'scope':'global','lang':'es','expected_version':review.body['draft']['version'],'authorization_id':self.authorize('publish','cms:global:es')})
        self.assertEqual(published.status,200,published.body)
        self.assertTrue(self.app.media_file(media['id'],'')[0].is_file())

    def test_last_owner_production_fail_closed_and_empty_metrics(self):
        owner=self.admin.call('GET','/session').body['user']
        self.assertEqual(self.admin.call('PATCH','/admin/users/'+owner['id'],{'role':'manager','branch_ids':['playa']}).status,409)
        empty=self.admin.call('GET','/admin/dashboard').body['kpis']
        self.assertEqual(empty['orders'],0);self.assertIsNone(empty['nps']);self.assertIsNone(empty['average_ticket_cents'])
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):Application(directory,self.seed_path,demo=False,project_dir=self.project,env={})
            with self.assertRaises(ValueError):Application(directory,self.seed_path,demo=True,project_dir=self.project,env={'STRIPE_SECRET_KEY':'sk_live_no','QH_ALLOW_LIVE_PAYMENTS':'1'})
        self.assertFalse(self.app.operator_matches({'operator_id':'operator-pending-playa'}))

    def test_pdc_centro_scenario_flag_is_strict_demo_only(self):
        with self.app.storage.transaction() as db:
            branch = self.app.branch(db, 'tulum')
        branch.update({'ordering_enabled': True, 'verified': False})
        payload = {'branch_id': 'tulum', 'modality': 'pickup',
                   'items': [{'product_id': 'waffle', 'quantity': 1, 'modifiers': []}]}
        for flag in (None, False, 'true', 1):
            branch['demo_scenario_enabled'] = flag
            with self.app.storage.transaction() as db:
                db.execute('UPDATE branches SET data=? WHERE id=?', (json.dumps(branch), 'tulum'))
            self.assertEqual(self.client.call('POST', '/quotes', payload).status, 409)
        branch['demo_scenario_enabled'] = True
        with self.app.storage.transaction() as db:
            db.execute('UPDATE branches SET data=? WHERE id=?', (json.dumps(branch), 'tulum'))
        self.assertEqual(self.client.call('POST', '/quotes', payload).status, 200)
        self.assertFalse(branch['verified'])
        for blocked in ({'paused': True}, {'ordering_enabled': False}, {'status': 'temporarily_closed'}):
            with self.assertRaises(APIError):
                self.app.check_ordering(branch | blocked)
        with tempfile.TemporaryDirectory() as directory:
            production = Application(directory, self.seed_path, demo=False, project_dir=self.project,
                base_url='https://example.test', env={'QH_SECRET': 'x' * 40,
                'QH_ADMIN_EMAIL': 'owner@production.test', 'QH_ADMIN_PASSWORD': 'LongProductionPassword123!'})
            with self.assertRaises(APIError) as denied:
                production.check_ordering(branch | {'status': 'active', 'tax_verified': True})
            self.assertEqual(denied.exception.code, 'branch_unverified')

    def test_loyalty_statistics_cover_full_ledger_and_keep_branch_scope(self):
        member = Client(self.app); member_id = member.login('customer')['id']
        other_id = self.register(mail='another-member@example.test')['id']
        with self.app.storage.transaction() as db:
            entries = [(f'ledger-many-{i}', member_id, 'playa', None, 1, 'earn', f'fixture-earn-{i}', now()) for i in range(1205)]
            entries += [(f'ledger-kind-{i}', member_id, 'playa', None, points, kind, f'fixture-kind-{i}', now())
                        for i, (points, kind) in enumerate([(-20, 'redeem'), (5, 'redemption_return'), (-3, 'earn_refund_reverse')])]
            entries += [('ledger-test-west-shared', member_id, 'test-west', None, 40, 'earn', 'fixture-test-west-shared', now()),
                        ('ledger-test-west-other', other_id, 'test-west', None, 10, 'earn', 'fixture-test-west-other', now())]
            db.executemany('INSERT INTO ledger VALUES(?,?,?,?,?,?,?,?)', entries)
            rules = self.app.loyalty(db)
            rules['rewards'] = [{'id': 'demo-credit', 'name': 'Demo: descuento de $10', 'points': 10}]
            db.execute("UPDATE meta SET value=? WHERE key='loyalty'", (json.dumps(rules),))
        response = self.admin.call('GET', '/admin/loyalty')
        self.assertEqual(response.status, 200)
        result = response.body
        self.assertEqual(len(result['items']), 1000)
        self.assertEqual(result['mode'], 'demo')
        self.assertEqual(result['rules']['rewards'][0]['points'], 10)
        self.assertEqual(result['stats'], {'members': 2, 'movements': 1210, 'points_earned': 1255,
            'points_redeemed': 20, 'points_returned': 5, 'points_reversed': 3, 'net_points': 1237})
        branches = {row['branch_id']: row for row in result['by_branch']}
        self.assertEqual(len(branches), 4)
        self.assertEqual(branches['tulum']['movements'], 0)
        self.assertEqual(branches['playa']['members'], 1)
        self.assertEqual(branches['test-west']['members'], 2)
        for metric in ('movements', 'points_earned', 'points_redeemed', 'points_returned', 'points_reversed', 'net_points'):
            self.assertEqual(sum(row[metric] for row in branches.values()), result['stats'][metric])
        manager = Client(self.app); manager.login('manager')
        scoped = manager.call('GET', '/admin/loyalty').body
        self.assertEqual([r['branch_id'] for r in scoped['by_branch']], ['playa'])
        self.assertEqual(scoped['stats']['members'], 1)
        self.assertEqual(scoped['stats']['points_earned'], 1205)
        self.assertEqual(scoped['stats']['net_points'], 1187)
        self.assertTrue(all(r['branch_id'] == 'playa' for r in scoped['items']))
        self.assertEqual(manager.call('GET', '/admin/loyalty', q={'branch_id': 'test-west'}).status, 403)
        self.assertEqual(member.call('GET', '/admin/loyalty').status, 403)

    def test_production_operator_tax_price_gates_and_demo_disabled(self):
        with tempfile.TemporaryDirectory() as directory:
            env={'QH_SECRET':'x'*40,'QH_ADMIN_EMAIL':'owner@production.test','QH_ADMIN_PASSWORD':'LongProductionPassword123!',
                 'STRIPE_SECRET_KEY':'sk_test_fixture','STRIPE_WEBHOOK_SECRET':'whsec_fixture','QH_OPERATOR_ID':'op-main'}
            app=Application(directory,self.seed_path,demo=False,project_dir=self.project,base_url='https://example.test',env=env)
            owner=Client(app)
            self.assertEqual(owner.call('POST','/auth/login',{'email':'owner@production.test','password':env['QH_ADMIN_PASSWORD']}).status,200)
            guest=Client(app)
            self.assertEqual(guest.call('POST','/demo-payments/anything',{'result':'paid'}).status,404)
            body={'branch_id':'playa','modality':'pickup','items':[{'product_id':'waffle','quantity':1}]}
            self.assertEqual(guest.call('POST','/quotes',body).status,409)
            self.assertEqual(owner.call('PATCH','/admin/branches/playa',{'verified':True,'status':'active','tax_verified':True,'tax_rate_bps':1600,'operator_id':'op-other'}).status,200)
            self.assertEqual(guest.call('POST','/quotes',body).status,409)
            self.assertEqual(owner.call('PATCH','/admin/offers/playa/waffle',{'price_verified':True}).status,200)
            quote=guest.call('POST','/quotes',body)
            self.assertEqual(quote.status,200,quote.body)
            self.assertEqual(quote.body['product_tax_cents'],2758)
            self.assertNotIn('stripe',guest.call('GET','/bootstrap').body['payment_methods'])
            owner.call('PATCH','/admin/branches/playa',{'operator_id':'op-main'})
            self.assertIn('stripe',guest.call('GET','/bootstrap').body['payment_methods'])
            self.assertIn('Secure',guest.call('POST','/auth/logout',{}).headers['Set-Cookie'])
            with self.assertRaises(ValueError):Application(directory,self.seed_path,demo=True,project_dir=self.project,env={})

    def test_malformed_json_objects_and_upload_limits(self):
        for body in ([],[1],42,'string',None):
            response=self.app.request('POST','/quotes',body=body,session_token=self.client.token,csrf=self.client.csrf)
            self.assertEqual(response.status,400)
        for payload in ({'branch_id':[],'modality':'pickup','items':[]},
                        {'branch_id':'playa','modality':'pickup','items':[{'product_id':[],'quantity':1}]}):
            self.assertEqual(self.client.call('POST','/quotes',payload).status,400)
        self.assertEqual(self.signed_event({'id':'evt_malformed','type':'checkout.session.completed','livemode':False,'data':[]}).status,400)
        self.assertEqual(self.signed_event({'id':'evt_malformed','type':'checkout.session.completed','livemode':False,'data':{'object':{'metadata':[]}}}).status,400)
        self.assertEqual(self.admin.call('POST','/cms/media',{'filename':'../x.png','mime':'image/png','upload_base64':'YWJj'}).status,400)
        self.assertEqual(self.admin.call('POST','/cms/media',{'filename':'x.png','mime':'image/png','upload_base64':'not base64'}).status,400)
        self.assertEqual(self.admin.call('POST','/cms/media',{'filename':'x.jpg','mime':'image/jpeg','upload_base64':base64.b64encode(self.png()).decode()}).status,400)
        self.assertEqual(self.admin.call('POST','/cms/media',{'filename':'x.png','mime':'image/png','upload_base64':'A'*(34*1024*1024+1)}).status,413)

    def test_uncertain_refund_reserves_balance_and_retries_same_intent(self):
        order,_=self.order();self.pay(order)
        with self.app.storage.transaction() as db:
            db.execute("UPDATE orders SET payment_method='stripe',stripe_payment_intent='pi_pending' WHERE id=?",(order['id'],))
        self.app.demo=False
        calls=[]
        def uncertain(order,refund):
            calls.append(refund['id'])
            raise APIError(502,'provider','uncertain')
        self.app.stripe.refund=uncertain
        body={'amount_cents':15000,'reason':'Pending test','idempotency_key':'stable-refund-key'}
        result=self.admin.call('POST','/admin/orders/'+order['id']+'/refund',body)
        self.assertEqual(result.status,202)
        self.assertEqual(result.body['refund']['status'],'pending')
        self.assertEqual(self.admin.call('POST','/admin/orders/'+order['id']+'/refund',{**body,'idempotency_key':'other-refund-key'}).status,409)
        def succeeded(order,refund):
            calls.append(refund['id'])
            return {'id':'re_pending','amount':15000,'currency':'mxn','payment_intent':'pi_pending','status':'succeeded'}
        self.app.stripe.refund=succeeded
        confirmed=self.admin.call('POST','/admin/orders/'+order['id']+'/refund',body)
        self.assertEqual(confirmed.status,200,confirmed.body)
        self.assertEqual(confirmed.body['order']['refunded_cents'],15000)
        self.assertEqual(calls[0],calls[1])

    def test_delivery_zone_approval_owner_only(self):
        manager = Client(self.app); manager.login('manager')
        current = self.admin.call('GET', '/admin/branches').body['items']
        branch = next(item for item in current if item['id'] == 'playa')
        zones = branch['delivery_zones']
        zones[0]['verified'] = True
        self.assertEqual(manager.call('PATCH', '/admin/branches/playa', {'delivery_zones': zones}).status, 403)
        self.assertEqual(self.admin.call('PATCH', '/admin/branches/playa', {'delivery_zones': zones}).status, 200)
        self.assertEqual(manager.call('PATCH', '/admin/branches/playa', {'delivery_zones': zones, 'paused': False}).status, 200)
        zones[0]['fee_cents'] += 100
        self.assertEqual(manager.call('PATCH', '/admin/branches/playa', {'delivery_zones': zones}).status, 403)
        zones[0]['verified'] = False
        self.assertEqual(manager.call('PATCH', '/admin/branches/playa', {'delivery_zones': zones}).status, 200)
        zones[0]['verified'] = 'true'
        self.assertEqual(self.admin.call('PATCH', '/admin/branches/playa', {'delivery_zones': zones}).status, 400)
        self.assertEqual(manager.call('PATCH', '/admin/branches/playa', {'operator_id': 'valid-operator'}).status, 403)
        self.assertEqual(self.admin.call('PATCH', '/admin/branches/playa', {'operator_id': ''}).status, 400)
        self.assertEqual(self.admin.call('PATCH', '/admin/branches/playa', {'tax_rate_bps': 1600, 'tax_verified': True}).status, 200)
        changed = manager.call('PATCH', '/admin/branches/playa', {'tax_rate_bps': 1500})
        self.assertEqual(changed.status, 200)
        self.assertFalse(changed.body['branch']['tax_verified'])
        self.assertEqual(self.admin.call('PATCH', '/admin/branches/playa', {'tax_verified': 'yes'}).status, 400)

    def test_http_private_files_range_and_csrf(self):
        httpd=ThreadingHTTPServer(('127.0.0.1',0),Handler);httpd.app=self.app
        thread=threading.Thread(target=httpd.serve_forever,daemon=True);thread.start()
        self.addCleanup(httpd.server_close);self.addCleanup(httpd.shutdown)
        base='http://127.0.0.1:'+str(httpd.server_address[1])
        def get(path,headers=None):
            try:
                response=urllib.request.urlopen(urllib.request.Request(base+path,headers=headers or {}),timeout=3)
            except urllib.error.HTTPError as error:
                response=error
            return response.code,response.read(),response.headers
        self.assertEqual(get('/')[0],200)
        self.assertEqual(get('/analisis/')[0],401)
        self.assertEqual(get('/backend/service.py')[0],404)
        self.assertEqual(get('/.local/ACCESOS-LOCALES.txt')[0],404)
        self.assertEqual(get('/%2e%2e/README.md')[0],400)
        status,data,headers=get('/assets/test.css',{'Range':'bytes=0-3'})
        self.assertEqual(status,206);self.assertEqual(data,b'body')
        self.assertEqual(headers['X-Content-Type-Options'],'nosniff')
        self.assertEqual(get('/analisis/',{'Cookie':'qh_session='+self.admin.token})[0],200)
        self.assertEqual(get('/media-hub/raw/facebook-posts-items.json',{'Cookie':'qh_session='+self.admin.token})[0],404)

    def hosted_demo(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        return Application(directory.name, self.seed_path, demo=True, project_dir=self.project,
                           base_url='https://quehuevos.softvibes.art', env={})

    def test_staff_document_navigation_returns_to_login_without_changing_api_permissions(self):
        httpd = ThreadingHTTPServer(('127.0.0.1', 0), Handler); httpd.app = self.app
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.server_close); self.addCleanup(httpd.shutdown)
        base = 'http://127.0.0.1:' + str(httpd.server_address[1])
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args, **kwargs):
                return None
        opener = urllib.request.build_opener(NoRedirect())
        def get(path, headers=None, method='GET'):
            try:
                response = opener.open(urllib.request.Request(base + path, headers=headers or {}, method=method), timeout=3)
            except urllib.error.HTTPError as error:
                response = error
            with response:
                return response.code, response.read(), response.headers
        for path in ('/entrega', '/entrega/', '/entrega/ejecutiva.html?slide=2', '/analisis/', '/media-hub/docs/digest.html'):
            status, body, headers = get(path, {'Accept': 'text/html'})
            self.assertEqual(status, 302)
            self.assertEqual(body, b'')
            target = urlparse(headers['Location'])
            self.assertEqual(target.path, '/admin/')
            self.assertFalse(target.netloc)
            self.assertEqual(parse_qs(target.query)['next'], [path])
            self.assertEqual(headers['Cache-Control'], 'no-store')
        self.assertEqual(get('/entrega/', {'Sec-Fetch-Mode': 'navigate'}, method='HEAD')[0], 302)
        for path in ('/entrega/', '/media-hub/data/manifest.json', '/api/v1/admin/dashboard'):
            status, body, headers = get(path, {'Accept': 'application/json'})
            self.assertEqual(status, 401)
            self.assertNotIn('Location', headers)
            self.assertIn('error', json.loads(body))
        self.assertEqual(get('/api/v1/admin/dashboard', {'Accept': 'text/html'})[0], 401)
        self.assertEqual(get('/analisis/', {'Accept': 'text/html', 'Cookie': 'qh_session=' + self.admin.token})[0], 200)
        customer = Client(self.app); customer.login('customer')
        status, _, headers = get('/entrega/', {'Accept': 'text/html', 'Cookie': 'qh_session=' + customer.token})
        self.assertEqual(status, 403)
        self.assertNotIn('Location', headers)
        self.assertEqual(get('/analisisindex.html', {'Accept': 'text/html'})[0], 404)

    def test_https_demo_origin_and_secure_session_rotation(self):
        app = self.hosted_demo()
        client = Client(app)
        initial = client.token
        self.assertIn('; Secure', app.cookie_header(initial))
        self.assertNotIn('; Secure', self.app.cookie_header(self.client.token))
        for origin in ('http://127.0.0.1:8108', 'https://attacker.example', 'null'):
            denied = client.call('POST', '/auth/register', {'name': 'Test', 'email': 'hosted@example.test',
                                 'password': 'HostedTestPassword123!'}, headers={'Origin': origin})
            self.assertEqual(denied.status, 403)
            self.assertEqual(denied.body['error']['code'], 'origin')
        accepted = client.call('POST', '/auth/register', {'name': 'Test', 'email': 'hosted@example.test',
                               'password': 'HostedTestPassword123!'}, headers={'Origin': app.base_url})
        self.assertEqual(accepted.status, 200)
        self.assertNotEqual(client.token, initial)
        self.assertIn('; Secure', accepted.headers['Set-Cookie'])
        self.assertEqual(client.call('GET', '/session').body['mode'], 'demo')
        logout = client.call('POST', '/auth/logout', {}, headers={'Origin': app.base_url})
        self.assertEqual(logout.status, 200)
        self.assertIn('; Secure', logout.headers['Set-Cookie'])

    def test_https_demo_checkout_is_simulated_and_whatsapp_is_explicit(self):
        app = self.hosted_demo()
        def unexpected_provider(*args, **kwargs):
            self.fail('Hosted demo must never contact a payment provider.')
        app.stripe.call = unexpected_provider
        client = Client(app)
        order, body = self.order(client, method='stripe')
        # The idempotent response also regenerates the WhatsApp URL from the public origin.
        result = client.call('POST', '/orders', body)
        whatsapp = parse_qs(urlparse(result.body['whatsapp_url']).query)['text'][0]
        self.assertIn('DEMOSTRACIÓN', whatsapp)
        self.assertIn('NO PREPARAR NI COBRAR', whatsapp)
        self.assertIn(app.base_url + '/pedido/', whatsapp)
        self.assertNotIn('127.0.0.1', whatsapp)
        checkout = client.call('POST', '/orders/' + order['token'] + '/checkout', {})
        self.assertEqual(checkout.status, 200)
        self.assertEqual(checkout.body['mode'], 'demo')
        self.assertTrue(checkout.body['url'].startswith('/pago-demo/'))
        paid = client.call('POST', '/demo-payments/' + order['token'], {'result': 'paid'})
        self.assertEqual(paid.status, 200)
        self.assertEqual(paid.body['order']['payment_status'], 'paid')
        branch = next(b for b in client.call('GET', '/bootstrap').body['branches'] if b['id'] == 'playa')
        self.assertFalse(branch['verified'])

    def test_whatsapp_scenario_is_local_for_all_branches_and_cannot_enable_production(self):
        app = self.hosted_demo()
        def unexpected_provider(*args, **kwargs):
            self.fail('WhatsApp demo must never contact a payment provider.')
        app.stripe.call = unexpected_provider
        with app.storage.transaction() as db:
            for branch_id in ('playa', 'tulum', 'test-east', 'test-west'):
                branch = app.branch(db, branch_id)
                branch.update({'ordering_enabled': True, 'demo_scenario_enabled': True})
                db.execute('UPDATE branches SET data=? WHERE id=?', (json.dumps(branch), branch_id))
        client = Client(app)
        for branch_id in ('playa', 'tulum', 'test-east', 'test-west'):
            bootstrap = client.call('GET', '/bootstrap', q={'branch_id': branch_id}).body
            self.assertIn('whatsapp', bootstrap['payment_methods'])
            order, body = self.order(client, branch=branch_id, method='whatsapp')
            result = client.call('POST', '/orders', body).body
            self.assertIsNone(result['whatsapp_url'])
            self.assertIsNone(result['payment_url'])
            self.assertEqual(result['order']['payment_status'], 'pending')
            message = result['whatsapp_demo_message']
            for text in ('DEMOSTRACIÓN', 'NO ENVIAR', 'NO PREPARAR NI COBRAR', branch_id, order['number'],
                         f"${order['total_cents']/100:.2f}", app.base_url + '/pedido/'):
                self.assertIn(text, message)
            self.assertNotIn('wa.me', message)
        for invalid in ('true', 1, False, None):
            self.assertNotIn('whatsapp', app.payment_methods({'whatsapp': None, 'demo_scenario_enabled': invalid}))
        with tempfile.TemporaryDirectory() as directory:
            production = Application(directory, self.seed_path, demo=False, project_dir=self.project,
                base_url='https://example.test', env={'QH_SECRET': 'x' * 40,
                'QH_ADMIN_EMAIL': 'owner@production.test', 'QH_ADMIN_PASSWORD': 'LongProductionPassword123!'})
            with production.storage.transaction() as db:
                branch = production.branch(db, 'test-west')
                branch.update({'demo_scenario_enabled': True, 'status': 'active', 'verified': True,
                               'tax_verified': True, 'ordering_enabled': True})
                db.execute('UPDATE branches SET data=? WHERE id=?', (json.dumps(branch), 'test-west'))
                db.execute("UPDATE offers SET price_verified=1 WHERE branch_id='test-west'")
            visitor = Client(production)
            self.assertNotIn('whatsapp', visitor.call('GET', '/bootstrap', q={'branch_id': 'test-west'}).body['payment_methods'])
            quote = self.quote(visitor, branch='test-west')
            payload = {'quote_id': quote['id'], 'customer': {'name': 'Test', 'phone': '0000000000'},
                       'payment_method': 'whatsapp', 'consent_privacy': True, 'idempotency_key': 'whatsapp-production-block'}
            self.assertEqual(visitor.call('POST', '/orders', payload).status, 400)
            cash_order = visitor.call('POST', '/orders', payload | {'payment_method': 'cash'})
            self.assertEqual(cash_order.status, 201, cash_order.body)
            self.assertIsNone(cash_order.body['whatsapp_demo_message'])
            self.assertIsNone(cash_order.body['whatsapp_url'])

    def test_public_origin_configuration_fails_closed_and_live_is_blocked(self):
        public = 'https://quehuevos.softvibes.art'
        self.assertEqual(configured_base_url(True, 8108, {'QH_BASE_URL': public}), public)
        self.assertEqual(configured_base_url(True, 8108, {}), 'http://127.0.0.1:8108')
        self.assertEqual(configured_base_url(False, 8108, {}), '')
        self.assertEqual(normalize_base_url('https://QueHuevos.softvibes.art:443/', True), public)
        for invalid in ('', 'http://quehuevos.softvibes.art', 'https://user:pass@example.test',
                        'https://example.test/path', 'https://example.test?query=1',
                        'https://example.test#fragment', 'https://example.test:invalid',
                        'https://example.test:0', 'https://example.test\\other',
                        'https://example.test\n', '//example.test'):
            with self.subTest(origin=invalid), self.assertRaises(ValueError):
                normalize_base_url(invalid, True)
        with self.assertRaises(ValueError):
            normalize_base_url('http://127.0.0.1:8108', False)
        with self.assertRaisesRegex(ValueError, 'Demo nunca admite claves Stripe live'):
            Application(Path(self.tmp.name) / 'blocked-live', self.seed_path, demo=True,
                        project_dir=self.project, base_url=public,
                        env={'STRIPE_SECRET_KEY': 'sk_live_test_placeholder', 'QH_ALLOW_LIVE_PAYMENTS': '1'})

    def test_https_demo_proxy_headers_and_staff_documents(self):
        app = self.hosted_demo()
        admin = Client(app); admin.login('owner')
        customer = Client(app); customer.login('customer')
        for directory in (self.project / 'app/public/entrega', self.project / 'media-hub'):
            directory.mkdir(exist_ok=True)
            (directory / 'index.html').write_text('<html>Private document</html>')
        httpd = ThreadingHTTPServer(('127.0.0.1', 0), Handler); httpd.app = app
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.server_close); self.addCleanup(httpd.shutdown)
        internal = 'http://127.0.0.1:' + str(httpd.server_address[1])
        def get(path, token=''):
            # TLS terminates at the reverse proxy; the app ignores untrusted forwarded origins.
            headers = {'X-Forwarded-Proto': 'http', 'X-Forwarded-Host': 'attacker.example'}
            if token:
                headers['Cookie'] = 'qh_session=' + token
            try:
                response = urllib.request.urlopen(urllib.request.Request(internal + path, headers=headers), timeout=3)
            except urllib.error.HTTPError as error:
                response = error
            with response:
                return response.code, response.read(), response.headers
        status, body, headers = get('/api/v1/session')
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)['mode'], 'demo')
        self.assertEqual(headers['Strict-Transport-Security'], 'max-age=31536000')
        self.assertIn('; Secure', headers['Set-Cookie'])
        for path in ('/analisis/', '/media-hub/', '/entrega/'):
            self.assertEqual(get(path)[0], 401)
            self.assertEqual(get(path, customer.token)[0], 403)
            self.assertEqual(get(path, admin.token)[0], 200)

    def test_proxy_ip_requires_explicit_trust_local_peer_and_one_valid_ip(self):
        remote = '198.51.100.11'
        self.assertEqual(request_client_ip('127.0.0.1', remote), '127.0.0.1')
        self.assertEqual(request_client_ip('192.0.2.1', remote, True), '192.0.2.1')
        self.assertEqual(request_client_ip('127.0.0.1', remote, True), remote)
        self.assertEqual(request_client_ip('::1', '2001:db8::1', True), '2001:db8::1')
        for invalid in ('', 'unknown', '198.51.100.11, 198.51.100.12', 'fe80::1%eth0', '198.51.100.11:80'):
            self.assertEqual(request_client_ip('127.0.0.1', invalid, True), '127.0.0.1')

    def test_proxy_ip_keeps_http_login_attempts_separate(self):
        self.app.env['QH_TRUST_LOOPBACK_PROXY'] = '1'
        httpd = ThreadingHTTPServer(('127.0.0.1', 0), Handler); httpd.app = self.app
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.server_close); self.addCleanup(httpd.shutdown)
        url = 'http://127.0.0.1:' + str(httpd.server_address[1]) + '/api/v1/auth/login'
        mail = 'proxy-limits@example.test'
        payload = json.dumps({'email': mail, 'password': 'IncorrectTestPassword123!'}).encode()
        def attempt(real_ip):
            headers = {'Content-Type': 'application/json', 'Cookie': 'qh_session=' + self.client.token,
                       'X-CSRF-Token': self.client.csrf, 'X-Real-IP': real_ip,
                       'X-Forwarded-For': '203.0.113.100'}
            try:
                response = urllib.request.urlopen(urllib.request.Request(url, data=payload, headers=headers), timeout=3)
            except urllib.error.HTTPError as error:
                response = error
            with response:
                self.assertEqual(response.code, 401)
                response.read()
        attempt('198.51.100.11')
        attempt('198.51.100.12')
        attempt('invalid')
        self.app.env['QH_TRUST_LOOPBACK_PROXY'] = '0'
        attempt('198.51.100.13')
        with self.app.storage.transaction() as db:
            counts = {row['key']: row['count'] for row in db.execute('SELECT key,count FROM attempts')}
        expected = {hashlib.sha256((ip + '|' + mail).encode()).hexdigest(): count
                    for ip, count in [('198.51.100.11', 1), ('198.51.100.12', 1), ('127.0.0.1', 2)]}
        self.assertEqual(counts, expected)

if __name__=='__main__':
    unittest.main(verbosity=2)
