"""The real trial, once. usage: real.py shift.npz"""
import sys,numpy as np
from shift import *
z=np.load(sys.argv[1]);Y=z['Y'];tou=z['tou'];half=z['half'];c=Clock(z['low'],z['high']);v='24h, smooth';rng=np.random.default_rng(7)
s=c.low&c.y13;print('cheap hours',s.sum(),'| ordinary hours within a day of them',c.near[v].sum(),'| quiet hours used for the ratio',c.quiet[v].sum())
def run(name,P,F,draws=1000,v=v):
    A,B=Y[P],Y[F];e,t,u=split(c,A.sum(0,dtype=float),B.sum(0,dtype=float),v);R=[]
    for _ in range(draws//100):
        a=rng.multinomial(len(P),np.full(len(P),1/len(P)),100).astype('float32')@A;b=rng.multinomial(len(F),np.full(len(F),1/len(F)),100).astype('float32')@B
        for x,y in zip(a,b): R.append(split(c,x.astype(float),y.astype(float),v))
    R=np.array(R);p=lambda q:np.percentile(q,[2.5,97.5]).round(1).tolist();m=np.where(R[:,0]>0,np.clip(R[:,1]/R[:,0],0,1),np.where(R[:,1]>0,1,0))
    near=A[:,c.near[v]].sum(dtype=float)
    print(f"{name}: priced {len(P)}, flat {len(F)} | extra in cheap hours {100*e/u:.1f}% {p(100*R[:,0]/R[:,2])} | taken from nearby hours {100*t/(near+t):.2f}% of their use, {100*t/u:.1f}% of cheap-hour use {p(100*R[:,1]/R[:,2])} | moved share {moved(e,t):.0%} {p(100*m)} raw {t/e:.2f}",flush=True)
P,F=np.flatnonzero(tou),np.flatnonzero(~tou)
run('ALL',P,F)
if len(sys.argv)>2:
    for h in(0,1): run(f'half {"AB"[h]}',np.flatnonzero(tou&(half==h)),np.flatnonzero(~tou&(half==h)),400)
    # the same sums for flat homes posing as priced: should find nothing
    q=rng.permutation(F);run('flat as priced',q[:793],q[793:],400)
    for w in VERSIONS[:3]: run('version '+w,P,F,200,w)
