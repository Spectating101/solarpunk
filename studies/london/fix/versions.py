import numpy as np
NAMES=['own','own+group','before','before, one ratio','before, matched','smaller']
class Data:
    def __init__(s,path,half):
        z=np.load(path);k=z['half']==half;s.__dict__.update({n:z[n][k].astype(float) if n not in('tou','half') else z[n][k] for n in z.files});s.lowt=s.low.sum(2)
def match(d,C,pool,per):
    f=np.c_[np.log(d.total+1),d.evening*8];free=np.ones(len(pool),bool);F=f[pool];out=[]
    for _ in range(per):
        for c in C: x=((F-f[c])**2).sum(1);x[~free]=9e9;j=x.argmin();free[j]=False;out.append(pool[j])
    return np.array(out)
def nets(d,C,K,KM=None,up=0.,down=0.):
    """Monthly extra use for each version. up: planted rise in cheap hours; down: planted fall in ordinary hours, which lowers `own` usual."""
    low=d.low[C].sum(0);c=low.sum(1)*(1+up);u=d.ownu[C].sum(0)*(1-down);o={'own':c-u};k=d.lowt[K].sum(0);o['own+group']=c-u*k/d.ownu[K].sum(0)
    def bef(G,one=False):
        cb,kb=d.before[C].sum(0),d.before[G].sum(0);r=np.full(48,cb.sum()/kb.sum()) if one else cb/kb;return c-(d.low[G].sum(0)*r).sum(1)
    o['before']=bef(K);o['before, one ratio']=bef(K,True);o['before, matched']=bef(KM if KM is not None else K);o['smaller']=np.minimum(o['own'],o['before']);return o,c
paid=lambda net,used:100*np.maximum(net,0).sum()/used.sum()
def cases(d,runs,seed,n=50,m=200):
    rng=np.random.default_rng(seed);flat=np.flatnonzero(~d.tou);big=flat[d.total[flat]>=np.quantile(d.total[flat],.75)];eve=flat[d.evening[flat]>=np.quantile(d.evening[flat],.75)];R={}
    for name,src,up,down in(('nothing offered',flat,0,0),('known response',flat,.10,.03),('biggest users',big,0,0),('evening users',eve,0,0)):
        E={v:[] for v in NAMES}
        for _ in range(runs):
            C=rng.choice(src,n,False);pool=np.setdiff1d(flat,C);K=rng.choice(pool,m,False);o,used=nets(d,C,K,match(d,C,pool,m//n),up,down);right=100*(up/(1+up)) if up else 0
            for v in NAMES: E[v].append((paid(o[v],used)-right,100*o[v].sum()/(used.sum()-o[v].sum())))
        R[name]={v:np.array(E[v]) for v in NAMES}
    return R
