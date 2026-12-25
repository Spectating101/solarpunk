import json,urllib.request as u,urllib.parse as p
B='https://dp.lowcarboncontracts.uk/api/3/action/'
def g(x): return json.load(u.urlopen(u.Request(B+x,headers={'User-Agent':'research-script/1.0'}),timeout=50))['result']
k=g('package_show?id=actual-cfd-generation-and-avoided-ghg-emissions');print(k['license_title'])
R=[r for r in k['resources'] if r.get('datastore_active')];print([(r['id'],r['name']) for r in R])
r=R[0]['id'];q=g(f'datastore_search?resource_id={r}&limit=1');print(q['total'],[f['id'] for f in q['fields']],q['records'])
idc=next(f['id'] for f in q['fields'] if f['id'].lower().replace('_','')=='cfdid')
out={}
for c in ['AAA-DOR-182','AAA-BAN-189','AAA-BAN-192','AR5-BWI-610','AR6-BEN-610','AR6-BWA-610','AR4-HHR-610','AR4-VWF-910','AR4-NKE-610','AR5-LIW-610']:
    x=g(f'datastore_search?resource_id={r}&limit=5000&filters='+p.quote(json.dumps({idc:c})));out[c]=x['records'];print(c,x['total'],*(x['records'][:1]))
json.dump(out,open('strike.json','w'))
C=json.load(open([f for f in __import__('glob').glob('cfd-contract*')][0]))
for x in C:
    if 'iking' in x['Name_of_CFD_Unit']: print(x)
