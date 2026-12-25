"""Two years of Elexon indicative settlement for British wind units: bid cash and accepted bid volume per half-hour. One small file per day, resumable."""
import json,gzip,os,sys,time,urllib.request,datetime as D
from concurrent.futures import ThreadPoolExecutor as T
H=os.path.dirname(os.path.abspath(__file__));B='https://data.elexon.co.uk/bmrs/api/v1/balancing/settlement/indicative'
W={x['elexonBmUnit'] for x in json.load(open(H+'/../wind/units.json')) if x['elexonBmUnit']}
def g(u):
    for k in range(5):
        try:
            r=urllib.request.urlopen(urllib.request.Request(B+u,headers={'User-Agent':'research-script/1.0','Accept-Encoding':'gzip'}),timeout=90);b=r.read()
            j=json.loads(gzip.decompress(b) if r.headers.get('Content-Encoding')=='gzip' else b);return j if isinstance(j,list) else j['data']
        except Exception as e: err=e;time.sleep(3*(k+1))
    raise err
def one(d):
    f=f'{H}/days/{d}.json'
    if os.path.exists(f): return
    try:
        c=[[x['bmUnit'],x['settlementPeriod'],x['totalCashflow']] for x in g(f'/cashflows/all/bid/{d}') if x['bmUnit'] in W and x['totalCashflow']]
        v=[[x['bmUnit'],x['settlementPeriod'],x['totalVolumeAccepted'],x['dataType']] for x in g(f'/volumes/all/bid/{d}') if x['bmUnit'] in W and x['totalVolumeAccepted']]
        json.dump({'cash':c,'vol':v},open(f+'.t','w'),separators=(',',':'));os.rename(f+'.t',f)
    except Exception as e: print('FAILED',d,repr(e)[:120],flush=True)
if __name__=='__main__':
    a=D.date(2024,12,1);days=[str(a+D.timedelta(i)) for i in range(730)]
    with T(12) as p: list(p.map(one,days))
    print('done',len(os.listdir(H+'/days')))
