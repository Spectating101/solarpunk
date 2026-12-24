import sys,json,numpy as np
S=sys.argv[1]; Y=['2010-2011','2011-2012','2012-2013']; Q=[]
for y in Y:
    d=np.load(f'{S}/syd_{y}.npz'); D=np.nansum(d['V'],2)/d['cap'][:,None]; D[np.isnan(d['V']).any(2)]=np.nan
    mo=[7,8,9,10,11,12,1,2,3,4,5,6]; M=np.stack([np.where(np.isfinite(D[:,d['month']==m]).all(1),D[:,d['month']==m].sum(1),np.nan) for m in mo],1)
    q=np.full_like(M,np.nan)
    for c in set(d['cell']):
        i=d['cell']==c; ref=np.nanmedian(M[i] if i.sum()>=10 else M,0); q[i]=M[i]/ref
    q[q<=0]=np.nan; Q.append((d['ids'],np.log(q)))
def L(a,b):
    assert (Q[a][0]==Q[b][0]).all(); return Q[b][1]-Q[a][1]
c,t=L(0,1),L(1,2); three=lambda l: np.stack([l[:,i:i+3].mean(1) for i in range(10)],1); R={}
for n,f in (('one month',lambda l:l),('three months',three)):
    C,T=f(c),f(t); C,T=C[np.isfinite(C)],T[np.isfinite(T)]; h=np.quantile(C,.99)
    R[n]=dict(limit_pct=round(100*(np.exp(h)-1),1),honest_flagged=round(100*(T>h).mean(),2),n=int(T.size),**{f'x{k}':round(100*(T+np.log(k)>h).mean(),1) for k in (1.05,1.1,1.15,1.25,1.5)},spread_sd=round(float(1.4826*np.median(np.abs(T-np.median(T)))),3)); print(n,R[n])
json.dump(R,open('history_results.json','w'),indent=1)
