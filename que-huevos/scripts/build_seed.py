#!/usr/bin/env python3
"""Build a curated, source-traceable menu. Prices are documentary, never approved for sales."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
downloads = json.loads((ROOT/'research/raw/media-downloads.json').read_text())
urls = {r['id']: r['url'] for r in downloads}
categories = [('favoritos','Los favoritos','The favorites'),('huevos','Huevos a tu manera','Eggs, your way'),('tacos','Tacos y antojos','Tacos & cravings'),('sandwiches','Entre panes','Between bread'),('dulce','El lado dulce','The sweet side'),('combos','Un desayuno completo','Breakfast combos'),('cafe','Coffee time','Coffee time'),('fresco','Algo fresco','Fresh & fruity')]
# Branch | category | Spanish name | original English label | MXN. Factual data only.
rows = '''playa|favoritos|Avocado toast|Avocado toast|190
playa|favoritos|Burrito desayuno|Breakfast burrito|280
playa|favoritos|Enfrijoladas|Enfrijoladas|197
playa|favoritos|Enchiladas suizas con pollo|Chicken Swiss enchiladas|250
playa|favoritos|Chilaquiles|Chilaquiles|172
playa|huevos|Revueltos a la mexicana con espinacas|Mexican-style scrambled eggs with spinach|130
playa|huevos|Revueltos a la mexicana con chorizo|Mexican-style scrambled eggs with chorizo|150
playa|huevos|Revueltos con jamón|Scrambled eggs with ham|152
playa|huevos|Estrellados con tocino y papas|Fried eggs, bacon & potatoes|190
playa|huevos|Estrellados con arrachera y papas|Fried eggs, steak & potatoes|242
playa|huevos|Motuleños|Motuleño eggs|180
playa|huevos|Rancheros|Ranchero eggs|190
playa|huevos|Rancheros con arrachera|Ranchero eggs & steak|297
playa|huevos|Divorciados con chilaquiles|Divorced eggs & chilaquiles|190
playa|huevos|Burrito vegetariano|Vegetarian burrito|277
playa|huevos|Omelette de queso (3 huevos)|Three-egg cheese omelette|140
playa|tacos|Tacos de huevo entomatado|Egg tacos in tomato sauce|142
playa|tacos|Tacos de huevo con chorizo|Egg & chorizo tacos|162
playa|tacos|Tacos de pollo|Chicken tacos|207
playa|tacos|Tacos de arrachera|Steak tacos|257
playa|sandwiches|Sandwich de queso|Cheese sandwich|167
playa|sandwiches|Sandwich vegetariano|Vegetarian sandwich|227
playa|sandwiches|Sandwich Scuba|Scuba sandwich|257
playa|sandwiches|Hamburguesa a la parrilla|Grilled burger|252
playa|combos|Chilaquiles medianos, dos huevos y café|Chilaquiles, two eggs & coffee|240
playa|combos|Pan tostado, fruta, yogurt, granola y café|Toast, fruit, yogurt, granola & coffee|242
playa|combos|Waffles medianos, dos huevos, tocino y café|Waffles, two eggs, bacon & coffee|322
playa|combos|Mega desayuno con café|Mega breakfast with coffee|352
playa|dulce|Hot cakes / waffles / pan francés|Pancakes / waffles / French toast|282
playa|dulce|Pan de plátano|Banana bread|92
playa|dulce|Pan tostado con mermelada|Toast & jam|97
playa|fresco|Bowl mango y chía|Mango & chia bowl|234
playa|fresco|Bowl frutos rojos y plátano|Berries & banana bowl|239
playa|fresco|Plato de fruta|Fruit plate|172
playa|fresco|Jugo de naranja|Orange juice|82
playa|fresco|Jugo verde|Green juice|102
playa|fresco|Limonada de maracuyá|Passionfruit lemonade|92
tulum|favoritos|Avocado toast|Avocado toast|187
tulum|favoritos|Burrito desayuno|Breakfast burrito|272
tulum|favoritos|Burrito vegetariano|Vegetarian burrito|277
tulum|favoritos|Sopes Acapulco|Acapulco sopes|177
tulum|favoritos|Enfrijoladas|Enfrijoladas|197
tulum|favoritos|Enmoladas|Mole enchiladas|215
tulum|favoritos|Enchiladas suizas|Swiss enchiladas|242
tulum|favoritos|Chilaquiles|Chilaquiles|172
tulum|favoritos|Chilaquiles con castacán|Chilaquiles with pork belly|297
tulum|huevos|Revueltos a la mexicana con espinacas|Mexican-style scrambled eggs with spinach|127
tulum|huevos|Revueltos a la mexicana con chorizo|Mexican-style scrambled eggs with chorizo|147
tulum|huevos|Revueltos con jamón|Scrambled eggs with ham|152
tulum|huevos|Estrellados con tocino|Fried eggs & bacon|182
tulum|huevos|Estrellados con arrachera y papas|Fried eggs, steak & potatoes|242
tulum|huevos|Motuleños|Motuleño eggs|172
tulum|huevos|Divorciados con chilaquiles|Divorced eggs & chilaquiles|182
tulum|huevos|Rancheros en cazuela|Ranchero eggs|182
tulum|huevos|Rancheros con arrachera|Ranchero eggs & steak|297
tulum|huevos|Benedictinos|Eggs Benedict|237
tulum|huevos|Omelette de espinacas|Spinach omelette|162
tulum|huevos|Omelette vegetariano|Vegetarian omelette|187
tulum|tacos|Tacos de birria|Birria tacos|190
tulum|tacos|Tacos de pollo|Chicken tacos|207
tulum|tacos|Tacos de arrachera|Steak tacos|257
tulum|tacos|Quesabirrias|Quesabirrias|250
tulum|sandwiches|Sandwich de queso|Cheese sandwich|167
tulum|sandwiches|Sandwich vegetariano|Vegetarian sandwich|227
tulum|sandwiches|Sandwich Scuba|Scuba sandwich|257
tulum|sandwiches|Croissant de jamón|Ham croissant|227
tulum|sandwiches|Croissant de huevo con tocino|Egg & bacon croissant|237
tulum|sandwiches|Bagel New York|New York bagel|252
tulum|sandwiches|Smash burger|Smash burger|240
tulum|sandwiches|Veggie burger|Veggie burger|248
tulum|dulce|Hotcakes|Pancakes|282
tulum|dulce|Waffles|Waffles|282
tulum|dulce|Pan francés|French toast|282
tulum|dulce|Pan de plátano|Banana bread|92
tulum|dulce|Croissant|Croissant|52
tulum|dulce|Chocolatín|Pain au chocolat|60
tulum|dulce|Tulum roll|Tulum roll|74
tulum|combos|Combo de chilaquiles con café|Chilaquiles & coffee combo|232
tulum|combos|Combo de pan tostado con café|Toast & coffee combo|242
tulum|combos|Combo de waffles con café|Waffles & coffee combo|322
tulum|combos|Mega desayuno con café|Mega breakfast with coffee|352
tulum|fresco|Bowl mango y chía|Mango & chia bowl|232
tulum|fresco|Bowl frutos rojos y plátano|Berries & banana bowl|237
tulum|fresco|Jugo de naranja|Orange juice|82
tulum|fresco|Jugo verde|Green juice|102
tulum|fresco|Limonada de maracuyá|Passionfruit lemonade|92'''
products=[]
for idx,line in enumerate(rows.splitlines()):
 branch,cat,name,en,price=line.split('|'); food=cat not in ['cafe','fresco'] or name.startswith(('Bowl','Plato'))
 products.append({'id':f'{branch}-{idx+1:03d}','branch_ids':[branch],'category_id':cat,'name':name,'name_en':en,'price_cents':int(price)*100,'packaging_cents':2000 if branch=='playa' and food else 0,'available':True,'price_verified':False,'stock':None,'modifiers':[],'description':'','description_en':'','source_url':urls[branch+'-es.pdf'],'source_page':1 if food else 2,'source_id':f'menu-{branch}-es','source_observed_at':'2026-12-14','branch_overrides':{other:{'available':False} for other in ['playa','tulum'] if other!=branch}})
for branch in ['playa','tulum']:
 for name,en,hot,cold in [('Americano','Americano',52,57),('Espresso','Espresso',52,57),('Capuccino','Cappuccino',87,92),('Latte','Latte',87,92),('Flat white','Flat white',92,97),('Dirty chai latte','Dirty chai latte',92,97),('Matcha latte','Matcha latte',82,92),('Chocolate','Hot chocolate',62,67)]:
  products.append({'id':branch+'-cafe-'+str(len(products)),'branch_ids':[branch],'category_id':'cafe','name':name,'name_en':en,'price_cents':hot*100,'packaging_cents':0,'available':True,'price_verified':False,'stock':None,'description':'Caliente o frío, a tu gusto.','description_en':'Hot or iced, your way.','modifiers':[{'id':'temperature','name':'Temperatura','required':True,'min':1,'max':1,'options':[{'id':'hot','name':'Caliente','price_cents':0},{'id':'iced','name':'Frío','price_cents':(cold-hot)*100}]}],'source_url':urls[branch+'-es.pdf'],'source_page':2,'source_id':'menu-'+branch+'-es','source_observed_at':'2026-12-14','branch_overrides':{b:{'available':False} for b in ['playa','tulum'] if b!=branch}})
for p in products:
 if p['name']=='Hot cakes / waffles / pan francés':
  p['modifiers']=[{'id':'dish','name':'Elige tu platillo','required':True,'min':1,'max':1,'options':[{'id':'pancakes','name':'Hot cakes','price_cents':0},{'id':'waffles','name':'Waffles','price_cents':0},{'id':'french-toast','name':'Pan francés','price_cents':0}]}]
 if p['name']=='Chilaquiles':
  p['modifiers']=[{'id':'salsa','name':'Salsa','required':True,'min':1,'max':1,'options':[{'id':'green','name':'Verde','price_cents':0},{'id':'red','name':'Roja','price_cents':0}]}]
branches=[]
for bid,name,city,address in [('playa','Playa del Carmen','Playa del Carmen','Quinta Avenida esquina calle 48, Playa del Carmen'),('tulum','Tulum · Aldea Zama','Tulum','Plaza NEA, Aldea Zama SM2 MZ1 LT12, Tulum')]:
 branches.append({'id':bid,'name':name,'city':city,'address':address,'timezone':'America/Cancun','status':'unverified','verified':False,'ordering_enabled':True,'demo_scenario_enabled':True,'demo_whatsapp_preview':True,'capacity_per_slot':12,'capacity_is_assumption':True,'paused':False,'hours':{d:[['07:00','15:00']] for d in ['mon','tue','wed','thu','fri','sat','sun']},'whatsapp':'529841696983' if bid=='playa' else None,'phone':None,'delivery_zones':[],'operator_id':'operator-pending-'+bid,'tax_verified':False,'tax_rate_bps':0,'packaging_flat_cents':2000 if bid=='tulum' else 0,'packaging_verified':False,'maps_url':'https://www.google.com/maps/search/?api=1&query='+('Que+Huevos+Quinta+Avenida+48+Playa+del+Carmen' if bid=='playa' else 'Que+Huevos+NEA+Aldea+Zama+Tulum'),'menu_pdf_es':urls[bid+'-es.pdf'],'menu_pdf_en':urls[bid+'-en.pdf'],'website':'https://quehuevos.com.mx/' if bid=='playa' else 'https://quehuevostulum.com.mx/','source_id':'site' if bid=='playa' else 'tulum-site'})
content={'es':{'hero_title':'Las mañanas saben mejor aquí.','hero_subtitle':'Huevos como te gustan, café sin prisa y una mesa en el Caribe.','announcement':'Breakfast · Lunch · Café','story':'Hay planes que empiezan con un café y terminan convirtiéndose en tu lugar favorito. Encuentra tu mañana en Playa del Carmen o Tulum.','hero_image':'/assets/img/playa-ambiente.jpg','cta_label':'Explorar el menú','gallery':[],'sections':{'favorites':True,'locations':True,'licenses':True},'content_verified':False},'en':{'hero_title':'Good mornings start here.','hero_subtitle':'Eggs your way, unhurried coffee and a table in the Caribbean.','announcement':'Breakfast · Lunch · Coffee','story':'Some plans start with coffee and become your favorite place. Find your morning in Playa del Carmen or Tulum.','hero_image':'/assets/img/playa-ambiente.jpg','cta_label':'Explore the menu','gallery':[],'sections':{'favorites':True,'locations':True,'licenses':True},'content_verified':False}}
seed={'schema_version':'qh-pilot-1','brand':{'name':'Qué Huevos','slug':'que-huevos','currency':'MXN','timezone':'America/Cancun','priorities':['restaurant','licenses'],'license_capture_approved':False,'menu_scope':'Selección digital documentada; consultar PDF para menú completo','source_date':'2026-12-14'},'branches':branches,'categories':[{'id':i,'name':es,'name_en':en} for i,es,en in categories],'products':products,'content':content,'loyalty':{'earn_every_cents':1000,'point_value_cents':100,'max_discount_percent':20,'approved':False,'rewards':[],'label':'Reglas propuestas, solo demo'}}
(ROOT/'app/config/seed.json').write_text(json.dumps(seed,ensure_ascii=False,indent=2)+'\n')
(ROOT/'research/menu-curado.json').write_text(json.dumps({'observed_at':'2026-12-14','scope':'curated-not-complete','operationally_verified':False,'products':products},ensure_ascii=False,indent=2)+'\n')
print(f'{len(products)} productos documentados; 2 sedes, menús y precios independientes; no aprobados para ventas.')
