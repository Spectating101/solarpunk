"""One small data file per farm for the page: half-hours, whole farm scaled to 10 MW. Shared prices in gb.js. Base 36, empty = 0."""
import json,re,sys,unicodedata
import where as W,farms as FF,numpy as np
def b(n):
    n=int(n);D='0123456789abcdefghijklmnopqrstuvwxyz';o=''
    while n:n,k=divmod(n,36);o=D[k]+o
    return o
run=lambda v:','.join(b(x) for x in np.rint(v))
NOTE='// Contains BMRS data (c) Elexon Limited copyright and database right 2026.\n';S='../site/farms/';L=[]
src=open('../build/site-v25-backup/wind-hard.js').read();g=lambda k:re.search(k,src).group(1)
if len(sys.argv)<2: open(S+'gb.js','w').write(NOTE+'// British market index, euro/MWh x 100, half-hours from 2025-12-01 UTC.\nexport default {t0:%s,lens:%s,price:"%s"};\n'%(g(r't0:(\d+)'),g(r'lens:(\[[^\]]+\])'),g(r'price:"([^"]+)"')))
for n,(us,ref) in FF.F.items():
    r=W.farm(us);a=W.about(ref)
    if r['off']<1: continue
    X=[W.unit(u) for u in us];off,made=sum(x[0] for x in X),sum(x[1] for x in X);s=20/r['cap']*1000
    i=re.sub(r'[^a-z0-9]+','-',n.lower().replace('’','')).strip('-')
    open(S+i+'.js','w').write(NOTE+f'// {n}: kW switched off by the grid / still made, for a 10 MW share of the farm.\nexport default {{off:"{run(off*s)}",out:"{run(made*s)}"}};\n')
    pay=lambda y,k:None if not np.isfinite(r[y][k]) or r[y]['use']/3<50 else round(float(r[y][k]),2)
    L.append(dict(id=i,name=n,units=us,mw=round(a.get('mw') or r['cap']),open=a['open'] and a['open'][:4],scheme={'old subsidy':'old','new contract':'new','none found':'none','unknown':'unknown'}[a['scheme']],left=a['left'] and round(a['left'],2),gwh=round(r['off'],1),share=round(float(r['share']),4),paid=pay('y2','need'),before=pay('v1','need'),pyA=float(r['y2']['use']*45),xy=a.get('xy')))
json.dump(L,open('list.json','w'));print(len(L),'farms')
