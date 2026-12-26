"""Checks chosen after seeing the real result. usage: checks.py shift.npz PART"""
import sys,numpy as np
from shift import *
z=np.load(sys.argv[1]);Y=z['Y'];tou=z['tou'];half=z['half'];part=sys.argv[2];rng=np.random.default_rng(11);v='24h, smooth';low,high=z['low'],z['high'];c=Clock(low,high)
def run(name,P,F,c,draws=300,v=v):
    A,B=Y[P],Y[F];e,t,u=split(c,A.sum(0,dtype=float),B.sum(0,dtype=float),v);R=[]
    for _ in range(draws//100):
        a=rng.multinomial(len(P),np.full(len(P),1/len(P)),100).astype('float32')@A;b=rng.multinomial(len(F),np.full(len(F),1/len(F)),100).astype('float32')@B
        for x,y in zip(a,b): R.append(split(c,x.astype(float),y.astype(float),v))
    R=np.array(R);m=np.where(R[:,0]>0,np.clip(R[:,1]/R[:,0],0,1),1);q=lambda x:np.percentile(x,[2.5,97.5]).round(0).tolist()
    print(f"{name}: extra {100*e/u:.1f}% {np.percentile(100*R[:,0]/R[:,2],[2.5,97.5]).round(1).tolist()} | moved {100*np.clip(t/e,0,1) if e>0 else float('nan'):.0f}% {q(100*m)} | extra clear {np.mean(R[:,0]>0)>=.975}",flush=True)
P,F=np.flatnonzero(tou),np.flatnonzero(~tou)
if part=='halves':
    for h in(0,1): run(f'half {"AB"[h]}',np.flatnonzero(tou&(half==h)),np.flatnonzero(~tou&(half==h)),c)
if part=='flat':
    for i in range(3): q=rng.permutation(F);run(f'flat homes posing as priced {i+1}',q[:793],q[793:],c,200)
if part=='days':
    # leave out cheap runs with a dear hour within a day: only the clean cheap events, which is what a turn-up scheme looks like
    n=len(low);i=np.flatnonzero(low);keep=np.zeros(n,bool)
    for r in np.split(i,np.flatnonzero(np.diff(i)>1)+1):
        if not high[max(0,r[0]-24):r[-1]+25].any(): keep[r]=True
    k=Clock(low,high);k.y13=k.y13;full=k.near[v].copy();near=np.zeros(n,bool)
    for j in np.flatnonzero(keep): near[max(0,j-24):j+25]=True
    other=np.zeros(n,bool)
    for j in np.flatnonzero(low&~keep): other[max(0,j-24):j+25]=True
    k.low=keep;k.near={v:full&near&~other};print('clean cheap hours',keep.sum(),'nearby',k.near[v].sum());run('cheap runs with no dear hour within a day',P,F,k)
if part=='dear':
    # what happened in dear hours: use taken out there may also have gone to cheap hours
    C,K=Y[P].sum(0,dtype=float),Y[F].sum(0,dtype=float);u=K*ratio(c,C,K,v);e,t,us=split(c,C,K,v);d=c.high&c.y13
    print(f"left out of dear hours: {100*(u-C)[d].sum()/u[d].sum():.1f}% of dear-hour use = {100*(u-C)[d].sum()/e:.0f}% of the extra in cheap hours")
    f=c.y13&~c.low&~c.high&~c.near[v];print(f"ordinary hours further than a day away: {100*(u-C)[f].sum()/u[f].sum():.2f}% below usual")
