import sys,json,numpy as np
S=sys.argv[1]; rng=np.random.default_rng(20261224); K=15; iu=np.triu_indices(K,1)
def left(X,Y,skip):
    """share of variance of each Y row left after best non-negative 2-neighbour fit from rows of X (skip[i] = row index not allowed)"""
    Xc=X-X.mean(1,keepdims=True); Yc=Y-Y.mean(1,keepdims=True); G=Xc@Xc.T; B=Yc@Xc.T; yy=(Yc**2).sum(1); xx=np.diag(G); out=[]
    for i in range(len(Y)):
        r=B[i]/np.sqrt(xx*yy[i]+1e-12)
        if skip[i]>=0: r=r.copy(); r[skip[i]]=-9
        t=np.argsort(-r)[:K]; g=G[np.ix_(t,t)]; b=B[i,t]; a,c=iu; det=g[a,a]*g[c,c]-g[a,c]**2+1e-9
        w1=(b[a]*g[c,c]-b[c]*g[a,c])/det; w2=(b[c]*g[a,a]-b[a]*g[a,c])/det; e2=np.where((w1>=0)&(w2>=0),w1*b[a]+w2*b[c],0)
        out.append(1-max(e2.max(),np.max(np.maximum(b,0)**2/np.diag(g)))/yy[i])
    return np.array(out)
def months(y):
    d=np.load(f'{S}/syd_{y}.npz')
    for m in range(1,13):
        V=np.nan_to_num(d['V'][:,d['month']==m]).reshape(300,-1).astype(float)/d['cap'][:,None]
        for c in sorted(set(d['cell'])):
            i=d['cell']==c
            if i.sum()>=K+3:
                X=V[i]; X=X[X.sum(1)>0]; yield X
cal=np.concatenate([left(X,X,np.arange(len(X))) for X in months('2010-2011')]); h=np.quantile(cal,.005)
H=[];F={.03:[],.1:[]};out={.03:[]}
for y in ('2011-2012','2012-2013'):
    for X in months(y):
        H.append(left(X,X,np.arange(len(X)))); n=len(X)
        for s in F:
            p=np.array([rng.choice(n,2,replace=False) for _ in range(20)]); Y=(X[p[:,0]]+X[p[:,1]])/2*(1+rng.normal(0,s,(20,X.shape[1]))); F[s].append(left(X,Y,np.full(20,-1)))
            if s==.03: # sources kept outside the scheme
                for j in range(5): k=np.ones(n,bool); k[p[j]]=False; out[s].append(left(X[k],Y[j:j+1],np.array([-1])))
H=np.concatenate(H); R=dict(limit=float(h),honest_n=len(H),honest_flagged=round(100*(H<h).mean(),2),missed_3pct=round(100*(np.concatenate(F[.03])>=h).mean(),1),missed_10pct=round(100*(np.concatenate(F[.1])>=h).mean(),1),missed_3pct_sources_outside=round(100*(np.concatenate(out[.03])>=h).mean(),1)); print(R); json.dump(R,open('blend_results.json','w'),indent=1)
