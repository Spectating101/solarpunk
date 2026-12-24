from load import *
import sys
z=np.load('monthly.npz');P=z['P'];U=homes()[P];M=masks();L=182;month=np.repeat(pd.date_range('2012-07-01','2013-06-30').month.to_numpy(),24)
def ours(m):
    n=U.shape[1];u=np.full((200,365,24),np.nan)
    for k in range(L,n):
        for h in range(24):
            if m[k,h]:
                i=[j for j in range(k-1,k-61,-1) if not m[j,h]][:10]
                if len(i)==10:u[:,k-L,h]=U[:,i,h].mean(1)
    return u.reshape(200,-1)
C,Q=slice(0,100),slice(100,200)
def ratio(pred,ok,w=None): # comparison group used / expected, hour by hour
    o=np.where(ok,X[Q],0);e=np.where(ok,np.maximum(pred[Q],0),0)
    if w is None: return o.sum(0)/np.maximum(e.sum(0),1e-9)
    return (w@o)/np.maximum(w@e,1e-9)
def score(usual,used,ok):
    d=np.where(ok,used-usual,0);net=np.stack([d[:,month==k].sum(1) for k in range(1,13)],1);return np.maximum(net,0).sum(),net
X=U[:,L:].reshape(200,-1);print('NaN share in OpenDSM predictions',{k:float(np.isnan(z[k]).mean().round(4)) for k in M})
sh=U[:,:L].mean(1);sh=sh/sh.sum(1,keepdims=True);dist=((sh[C][:,None]-sh[Q][None])**2).sum(2);W=np.zeros((100,100));[W.__setitem__((i,np.argsort(dist[i])[:8]),1) for i in range(100)]
def table(mk,E,sel=slice(0,100),only=None):
    m=mk[L:].ravel();B=ours(mk);ok=~np.isnan(B[0])&~np.isnan(E[C]).any(0)&m
    if only is not None: ok&=only
    b0,e0=np.nan_to_num(B[C]),np.nan_to_num(np.maximum(E[C],0));R={'B ours':b0,'E OpenDSM':e0}
    if not np.isnan(E[Q]).all(): R|={'F OpenDSM + 8 alike':e0*ratio(np.nan_to_num(E),ok,W),'H OpenDSM + 100':e0*ratio(np.nan_to_num(E),ok),'G ours + 100':b0*ratio(np.nan_to_num(B),ok)}
    x=X[C][sel];base=np.where(ok,x,0).sum();mu=np.stack([np.where(ok,x,0)[:,month==k].sum(1) for k in range(1,13)],1);print('judged hours',ok.sum(),'of',m.sum())
    for n,u in R.items():
        u=u[sel];f,net=score(u,x,ok);c,_=score(u,x*1.31,ok);g=mu>5
        rng=np.random.default_rng(1);per=np.maximum(net,0).sum(1),mu.sum(1);bs=[per[0][i].sum()/per[1][i].sum() for i in rng.integers(0,len(x),(1000,len(x)))]
        print(f"  {n:22s} false {100*f/base:5.2f}% ({100*np.quantile(bs,.025):.1f}-{100*np.quantile(bs,.975):.1f})  credit {100*c/(.31*base):4.0f}%  bias {100*net.sum()/base:+5.1f}%  home-month error {100*np.median(np.abs(net[g])/mu[g]):4.1f}%")
mf={k:m.ravel() for k,m in M.items()};how=IDX.dayofweek.to_numpy()*24+IDX.hour.to_numpy();S0=L*24;AB=[S0+int(np.argmax(month==k)) for k in (7,8,9,10,11,12,1,2,3,4,5,6)]+[len(IDX)]
def repair(k,E): # amendment 1 and 2
    E=E.copy();seenok=np.zeros(8760,bool);F=U.reshape(200,-1)
    for a,b in zip(AB,AB[1:]):
        tr=~mf[k][a-1440:a];E[:,a-S0:b-S0]=np.clip(E[:,a-S0:b-S0],0,F[:,a-1440:a][:,tr].max(1)[:,None]);seenok[a-S0:b-S0]=np.bincount(how[a-1440:a][tr],minlength=168)[how[a:b]]>0
    return E,seenok
if __name__=='__main__':
    import os
    for k in M:
        print('\n'+k,'as is');table(M[k],z[k]);E,s=repair(k,z[k]);print(k,'repaired');table(M[k],E,only=s)
        if os.path.exists('long.npz'): E,s=repair(k,np.load('long.npz')[k]);print(k,'repaired, 180 days');table(M[k],E,only=s)
    for f,ks in (('weekly.npz',['Viking']),('weekly2.npz',['Lochluichart','solar'])):
        if not os.path.exists(f): continue
        for k in ks:
            w=np.load(f)[k];w=np.where(np.arange(200)[:,None]<20,w,0);E,s=repair(k,w);E[100:]=np.nan;print(f'\n{k}, 20 homes, weekly refit, repaired');table(M[k],E,slice(0,20),s)
            q=z[k].copy();q[100:]=np.nan;E,s=repair(k,q);print('same 20, monthly');table(M[k],E,slice(0,20),s)
