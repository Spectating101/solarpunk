"""Pack one British wind unit for the page: 10 MW share, half-hours, London days. usage: wind.py UNIT CSV OUT 'display name'"""
import sys,json,csv,os,datetime as D

import numpy as np
from zoneinfo import ZoneInfo
import analyse as A
u,src,out,name=sys.argv[1:];r=next(x for x in A.R if x['u']==u);z=np.load(f"{A.H}/raw/{u}.npz");GBP=.8367;Z=ZoneInfo('Europe/London');U=D.timezone.utc
pn,d,q=z['pn'],z['down'],z['metered'];off=np.maximum(np.where(d>0,pn*r['k']-(pn-d),0),0);made=np.where(np.isnan(q),np.maximum(pn-d,0),np.maximum(q,0));s=10/r['cap']*2
P={}
for x in csv.DictReader(open(src)):
    y,m,dd=map(int,x['date'].split('-'));t=D.datetime(y,m,dd,tzinfo=Z).astimezone(U)+D.timedelta(minutes=30*(int(x['sp'])-1))
    if x['apx']: P[t]=float(x['apx'])/GBP
t0=D.datetime(2025,12,1,tzinfo=U);T=[t0+D.timedelta(minutes=30*i) for i in range(len(pn))];price=[];miss=0
for t in T:
    if t in P: price.append(P[t])
    else: miss+=1;price.append(price[-1])
lens={}
for t in T: k=t.astimezone(Z).date();lens[k]=lens.get(k,0)+1
assert len(lens)==365 and miss<=14,(len(lens),miss)
def b(n):
    n=int(n);D36='0123456789abcdefghijklmnopqrstuvwxyz';g=n<0;n=abs(n);o=''
    while n:n,k=divmod(n,36);o=D36[k]+o
    return ('-' if g else '')+(o or '')
run=lambda v:','.join(b(x) for x in v)
js=f"""// {name}, unit {u}, half-hours, 2025-12-01 to 2026-11-30. Contains BMRS data (c) Elexon Limited copyright and database right 2026.
// price: British market index, euro/MWh x 100 at 0.8367 pounds. off / out: kW switched off by the grid / still made, for a 10 MW share of the farm. Base 36, empty = 0.
export default {{name:{json.dumps(name)},t0:{int(t0.timestamp())},lens:{json.dumps(list(lens.values()),separators=(',',':'))},price:"{run([round(x*100) for x in price])}",off:"{run(np.rint(off*s*1000))}",out:"{run(np.rint(made*s*1000))}"}};
"""
open(out,'w').write(js);print(name,len(js)//1024,'KB missing prices',miss,'peak MW',round(((off+made)*s).max(),1),'off share',round(off.sum()/(off.sum()+made.sum()),3))
