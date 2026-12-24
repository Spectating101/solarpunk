import os,sys,csv,json,subprocess,datetime as D
import numpy as np,pandas as pd
d=pd.read_csv(os.environ['AUSGRID']+'/Solar home 2012-2013.csv',skiprows=1)
d=d[d['Consumption Category']=='GC'];cols=[c for c in d.columns if ':' in c or c in('0:00','24:00')];assert len(cols)==48,cols
d['day']=pd.to_datetime(d['date'],dayfirst=True);days=pd.date_range('2012-07-01','2013-06-30');piv={c:g.set_index('day') for c,g in d.groupby('Customer')}
U=[]
for c,g in piv.items():
    g=g[~g.index.duplicated()].reindex(days)[cols].to_numpy(float)
    if np.isnan(g).any(): continue
    U.append(g.reshape(365,24,2).sum(2))
U=np.array(U);print('homes',U.shape,'mean kWh/day',U.sum(2).mean().round(1))
M=json.loads(subprocess.run(['node','--input-type=module','-e','''import * as M from "../../spend.js";import h from "../../wind-hard.js";import u from "../../wind-usual.js";const o={};for(const S of [M.windSite(h,"Viking"),M.windSite(u,"Lochluichart"),M.solar]){const a=Array.from({length:365},()=>Array(24).fill(0));S.free.forEach((f,i)=>{const t=new Date((S.t0+i*S.step*3600)*1000),k=Math.floor((t-Date.UTC(2025,11,1))/864e5);if(k>=0&&k<365&&f>0.05)a[k][t.getUTCHours()]=1});o[S.id]=a}console.log(JSON.stringify(o))'''],capture_output=True,text=True,check=True).stdout)
start=(D.date(2025,12,1)-D.date(2025,7,1)).days
def run(mask,use,groups):
    n=len(use);usual=np.full((365,24,n),np.nan);se=usual.copy()
    for k in range(365):
        for h in range(24):
            if not mask[k,h]: continue
            i=[j for j in range(k-1,max(-1,k-61),-1) if not mask[j,h]][:10]
            if len(i)==10: x=use[:,i,h];usual[k,h]=x.mean(1);se[k,h]=x.std(1,ddof=1)*np.sqrt(1/10+1)
    diff=use.transpose(1,2,0)-usual;ok=~np.isnan(diff);month=np.array([x.month for x in days]);u0=np.where(ok,use.transpose(1,2,0),0)
    A=np.where(ok,np.maximum(diff,0),0).sum()
    z=np.where(ok,diff,0);v=np.where(ok,se**2,0);ms=[month==m for m in range(1,13)]
    net=np.array([z[m].sum((0,1)) for m in ms]);sd=np.sqrt(np.array([v[m].sum((0,1)) for m in ms]))
    B=np.maximum(net,0).sum();De=np.maximum(net-2*sd,0).sum();C=sum(np.maximum(net[:,g].sum(1),0).sum() for g in groups)
    return dict(A=A,B=B,C=C,D=De),u0.sum(),ok
rng=np.random.default_rng(20261224);p=rng.permutation(len(U));G=[p[i:i+50] for i in range(0,len(p)-49,50)]
for s,m in M.items():
    m=np.roll(np.array(m,bool),start,0);f,base,ok=run(m,U,G);V=U*(1+.31*m[None]);r,b2,_=run(m,V,G);true=b2-base
    print(f'\n{s}: spare in {m.mean():.0%} of hours, judged {ok[:,:,0].sum()}')
    print('  nobody responds, coins as % of ordinary use :',{k:f'{100*x/base:.1f}%' for k,x in f.items()})
    print('  31% response, coins as % of the true extra  :',{k:f'{100*x/true:.0f}%' for k,x in r.items()})
