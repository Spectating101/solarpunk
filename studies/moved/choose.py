"""Known answers. usage: choose.py shift.npz HALF RUNS SEED [versions, comma separated]"""
import sys,numpy as np
from shift import *
z=np.load(sys.argv[1]);h=int(sys.argv[2]);runs=int(sys.argv[3]);rng=np.random.default_rng(int(sys.argv[4]));V=sys.argv[5].split('|') if len(sys.argv)>5 else VERSIONS
ok=(z['half']==h)&~z['tou'];Y=z['Y'][ok];c=Clock(z['low'],z['high']);n=len(Y);print('half',h,'flat homes',n,flush=True)
for size in(50,100,250,500):
    E={}
    for _ in range(runs):
        p=rng.permutation(n);who=p[:size];K=Y[p[size:size+min(4*size,n-size)]].sum(0,dtype=float)
        for up in(.1,.2):
            for name,share,reach in(('0',0,24),('50',.5,24),('100',1,24),('50 over 72h',.5,72)):
                C=plant(c,Y,who,up,share,rng,reach)
                for v in V:
                    e,t,u=split(c,C,K,v);m=moved(e,t);E.setdefault((up,name,v),[]).append((100*(m-share) if m==m else np.nan,100*e/u-100*up))
    for up in(.1,.2):
        for v in V:
            r=[f"{k}: {np.nanmedian(np.abs(a[:,0])):4.0f} ({np.nanmean(a[:,0]):+4.0f})" for k in('0','50','100','50 over 72h') for a in[np.array(E[up,k,v])]];a=np.concatenate([np.array(E[up,k,v]) for k in('0','50','100')])
            print(f"{size:4d} homes +{up:.0%} {v:12s} moved-share error {np.nanmedian(np.abs(a[:,0])):4.1f} | extra error {np.median(np.abs(a[:,1])):4.1f} pts | by true share, typical (average) "+' '.join(r),flush=True)
