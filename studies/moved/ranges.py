"""Does the 95% range hold the truth? usage: ranges.py shift.npz HALF RUNS SEED WINDOW SIZE UP"""
import sys,numpy as np
from shift import *
z=np.load(sys.argv[1]);h=int(sys.argv[2]);runs=int(sys.argv[3]);rng=np.random.default_rng(int(sys.argv[4]));win=int(sys.argv[5]);size=int(sys.argv[6]);up=float(sys.argv[7]);DRAWS=100
Y=z['Y'][(z['half']==h)&~z['tou']];c=Clock(z['low'],z['high'],win);v='24h, smooth';n=len(Y);s=c.low&c.y13;plain=~c.low&~c.high&c.y13
def homes(who,share,reach):
    """the same planting as shift.plant, kept home by home"""
    X=Y[who].astype('float32');r=rng.choice(size,max(1,size//3),False);R=X[r].copy();k=up*X[:,s].sum()/R[:,s].sum();X[np.ix_(r,np.flatnonzero(s))]+=R[:,s]*k
    if share:
        i=np.flatnonzero(s)
        for q in np.split(i,np.flatnonzero(np.diff(i)>1)+1):
            w=np.arange(max(122*24,q[0]-reach),min(c.n,q[-1]+reach+1));w=w[plain[w]]
            if len(w): X[np.ix_(r,w)]-=share*(R[:,q].sum()*k)*R[:,w]/R[:,w].sum()
    return X
nothing=len(sys.argv)>8
if nothing: up=0.
for name,share,reach in((('nothing offered',0,24),) if nothing else(('0',0,24),('50',.5,24),('100',1,24),('50 over 72h',.5,72))):
    out=[]
    for _ in range(runs):
        p=rng.permutation(n);K=Y[p[size:size+min(4*size,n-size)]];X=homes(p[:size],share,reach);e,t,_u=split(c,X.sum(0,dtype=float),K.sum(0,dtype=float),v)
        m=len(K);A=rng.multinomial(size,np.full(size,1/size),DRAWS).astype('float32')@X;B=rng.multinomial(m,np.full(m,1/m),DRAWS).astype('float32')@K
        d=[];g=[]
        for a,b in zip(A,B): e2,t2,_u=split(c,a.astype(float),b.astype(float),v);g.append(e2>0);d.append(np.clip(t2/e2,0,1) if e2>0 else (1. if t2>0 else 0.))
        lo,hi=np.percentile(d,[2.5,97.5]);out.append((moved(e,t),lo,hi,np.mean(g)>=.975))
    o=np.array(out);print(f"window {win} homes {size} +{up:.0%} true {name:11s}: said {np.nanmedian(o[:,0]):.2f}, error {100*np.nanmedian(np.abs(o[:,0]-share)):.0f} pts, truth inside range {np.mean((o[:,1]<=share+1e-6)&(share-1e-6<=o[:,2])):.0%}, range width {np.median(o[:,2]-o[:,1]):.2f}, wholly above half {np.mean(o[:,1]>.5):.0%}, wholly below half {np.mean(o[:,2]<.5):.0%}, split given {np.mean(o[:,3]):.0%}, runs {len(o)}",flush=True)
