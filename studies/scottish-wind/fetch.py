"""One year of forecast, grid instructions and metered output for every British wind unit, as half-hourly MWh. Resumable: one file per unit."""
import json,urllib.request,time,sys,os,datetime as D
import numpy as np
from concurrent.futures import ThreadPoolExecutor as T
H=os.path.dirname(os.path.abspath(__file__));B='https://data.elexon.co.uk/bmrs/api/v1';N=365*1440;t0=int(D.datetime(2025,12,1,tzinfo=D.timezone.utc).timestamp()//60)
def g(u):
    for k in range(4):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(B+u,headers={'User-Agent':'research-script/1.0'}),timeout=120));return r if isinstance(r,list) else r['data']
        except Exception as e: err=e;time.sleep(4*(k+1))
    raise err
m=lambda s:int(D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()//60)-t0
def fill(rows):
    A=np.full(N,np.nan)
    for x in rows:
        a,b=m(x['timeFrom']),m(x['timeTo'])
        if b<=a: continue
        lo,hi=max(a,0),min(b,N)
        if hi>lo: A[lo:hi]=x['levelFrom']+(x['levelTo']-x['levelFrom'])*(np.arange(lo,hi)-a)/(b-a)
    return A
Y='from=2025-12-01T00:00Z&to=2026-12-01T00:00Z'
def one(x):
    u=x['elexonBmUnit'];f=f'{H}/raw/{u}.npz'
    if os.path.exists(f): return
    try:
        a=g(f'/datasets/BOALF/stream?{Y}&bmUnit={u}')
        if not a: np.savez_compressed(f,none=1);print(u,'no instructions',flush=True);return
        p=fill(g(f'/datasets/PN/stream?{Y}&bmUnit={u}'));A=fill(sorted(a,key=lambda r:(r['acceptanceTime'],r['acceptanceNumber'])))
        q=np.full(N//30,np.nan);seen={}
        for r in g(f'/datasets/B1610/stream?settlementDateFrom=2025-12-01&settlementDateTo=2026-11-30&bmUnit={u}'):
            i=(int(D.datetime.fromisoformat(r['halfHourEndTime']+'+00:00').timestamp()//60)-t0)//30-1
            if 0<=i<len(q): q[i]=r['quantity']
        d=np.where(np.isnan(A)|np.isnan(p),0,np.maximum(p-A,0)).reshape(-1,30).sum(1)/60
        np.savez_compressed(f,pn=np.nan_to_num(p).reshape(-1,30).sum(1)/60,down=d,instructed=(~np.isnan(A)).reshape(-1,30).any(1),metered=q,pnmissing=np.isnan(p).mean())
        print(u,x['bmUnitName'],'off MWh',round(d.sum()),'metered',round(np.nansum(q)),flush=True)
    except Exception as e: print('FAILED',u,repr(e)[:160],flush=True)
if __name__=='__main__':
    U=[x for x in json.load(open(H+'/units.json')) if x['elexonBmUnit']]
    with T(4) as p: list(p.map(one,sorted(U,key=lambda x:-float(x['generationCapacity'] or 0))))
    print('done',len(os.listdir(H+'/raw')),'of',len(U))
