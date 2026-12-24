import sys,json,pickle,warnings,numpy as np,pandas as pd
warnings.filterwarnings('ignore'); S,P=sys.argv[1:3]
def feats(v,g,cap):
    """per day: r/m, MAD of log r, sunshine, eligible"""
    v,g=np.asarray(v,float),np.asarray(g,float); r=np.where(g>0,v/np.where(g>0,g,1),np.nan); n=len(v)
    if n<31: return None
    W=np.lib.stride_tricks.sliding_window_view(r,30)[:n-30]; m=np.nanmedian(W,1); c=np.isfinite(W).sum(1)
    LW=np.where(W>0,np.log(np.where(W>0,W,1)),np.nan); lm=np.nanmedian(LW,1); s=1.4826*np.nanmedian(np.abs(LW-lm[:,None]),1)
    x=r[30:]/m; ok=(c>=15)&np.isfinite(x)&(m>.1*cap)
    return x,np.nan_to_num(s,nan=9),g[30:],ok,v[30:]
def pool(items):
    F=[feats(*i) for i in items if len(i[0])>=60]; days=sum(len(i[0]) for i in items if len(i[0])>=60)
    x,s,g,ok,v=[np.concatenate([f[k] for f in F]) for k in range(5)]; site=np.concatenate([np.full(len(f[0]),i) for i,f in enumerate(F)])
    return dict(x=x,s=s,g=g,ok=ok,v=v,site=site,days=days,n=len(F))
def score(d,rule):
    fl=lambda k: d['ok']&rule(d['x']*k,d['s'],d['g']); e=(d['g']>0)&(d['v']>0); a=fl(1)
    return dict(sites=d['n'],per1000=round(1000*a.sum()/d['days'],2),sites_flagged=round(100*len(set(d['site'][a]))/d['n'],1),**{f'x{k}':round(100*(fl(k)&e).sum()/e.sum(),1) for k in (1.5,2,3,5,10)})
old=lambda x,s,g: x>2.52
def new(z,f,gm): return lambda x,s,g: (np.log(np.maximum(x,1e-9))>np.maximum(z*s,f))&(g>=gm)
def syd(y):
    d=np.load(f'{S}/syd_{y}.npz'); D=d['V'].sum(2); return pool([(np.nan_to_num(D[i]) if not np.isnan(D[i]).all() else D[i],d['G'][i],d['cap'][i]) for i in range(len(D))])
cal=syd('2010-2011'); best=None
for z in (1.5,2,2.5,3,3.5,4,5,6):
    for f in (.2,.25,.3,.35,.4,.45,.5,.55,.6,.65,.7):
        for gm in (0,.5,1,1.5,2):
            r=score(cal,new(z,f,gm))
            if r['per1000']<=2.0 and (best is None or r['x2']>best[0]): best=(r['x2'],z,f,gm)
print('chosen on Sydney 2010-11: z,f,gmin =',best[1:]); R={'chosen':best[1:]}; N=new(*best[1:])
br=pickle.load(open(P+'/brpv/daily.pkl','rb')); hk=pickle.load(open(P+'/hk/daily.pkl','rb')); sets={'Sydney 2010-11 (tuned here)':cal,'Sydney 2011-12':syd('2011-2012'),'Sydney 2012-13':syd('2012-2013')}
B=[(p[3],p[4]) for p in br if p[0]!='PS_014']
sets['Brazil complete days']=pool([(t.kwh.values,t.ghi.values,c) for c,t in [(c,t[(t['cov']>.95)&(t.gcov>.95)]) for c,t in B]])
sets['Brazil outages kept']=pool([(t.kwh.values,t.ghi.values,c) for c,t in [(c,t[(t.kwh>0)&(t.gcov>.95)]) for c,t in B]])
sets['Hong Kong all']=pool([(h[4].kwh.values,h[4].ghi.values,h[3]) for h in hk])
sets['Hong Kong complete days']=pool([(t.kwh.values,t.ghi.values,c) for c,t in [(h[3],h[4][h[4]['cov']>.9]) for h in hk]])
for n,d in sets.items():
    R[n]={'old':score(d,old),'new':score(d,N)}; print(n); [print('   ',k,v) for k,v in R[n].items()]
json.dump(R,open('spike_results.json','w'),indent=1)
