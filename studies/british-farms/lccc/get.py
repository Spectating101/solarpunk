import json,urllib.request as u
B='https://dp.lowcarboncontracts.uk/api/3/action/'
def g(x): return json.load(u.urlopen(u.Request(B+x,headers={'User-Agent':'research-script/1.0'}),timeout=40))['result']
for d in ['cfd-contract-portfolio-status','cfd-to-bm-unit-mapping']:
    p=g('package_show?id='+d);print(d,p.get('license_title'),p.get('metadata_modified'))
    for r in p['resources']:
        print('  ',r['id'],r['name'],r['format'],r.get('last_modified'),r.get('datastore_active'))
        if r.get('datastore_active'):
            q=g(f"datastore_search?resource_id={r['id']}&limit=32000");json.dump(q['records'],open(f"{d}-{r['id'][:8]}.json",'w'));print('     rows',q['total'],[f['id'] for f in q['fields']]);print('     ',q['records'][:1])
