"""Chosen after half B was opened: shorter history and smaller groups, on all homes. usage: limits.py FIX.npz PART"""
import sys;import numpy as np
z=np.load(sys.argv[1]);flat=np.flatnonzero(~z['tou']);low=z['low'].astype(float);lt=low.sum(2);ow=z['ownu'].astype(float);H={'28 days':z['d28'],'56 days':z['d56'],'122 days':z['before']};H={k:v.astype(float) for k,v in H.items()}
rng=np.random.default_rng(int(sys.argv[2]))
def one(C,K,B0,up,down,B=200):
    wc=np.r_[np.ones((1,len(C))),rng.multinomial(len(C),np.full(len(C),1/len(C)),B)];wk=np.r_[np.ones((1,len(K))),rng.multinomial(len(K),np.full(len(K),1/len(K)),B)]
    c=wc@lt[C]*(1+up);own=c-wc@ow[C]*(1-down);kb=np.maximum(wk@B0[K],1);r=(wc@B0[C])/kb;s=np.minimum(own,c-np.einsum('bms,bs->bm',(wk@low[K].reshape(len(K),-1)).reshape(B+1,12,48),r));return 100*np.maximum(s[0],0).sum()/c[0].sum(),(s[1:].sum(1)>0).mean()>=.975
plan=[('122 days',5,20),('122 days',10,20),('122 days',10,40),('122 days',20,80)] if sys.argv[2]=='1' else [('28 days',50,200),('56 days',50,200),('122 days',50,200)]
for h,n,m in plan:
    t=[]
    for up,down in((0,0),(.10,.03)):
        x=[]
        for _ in range(200):
            C=rng.choice(flat,n,False);x.append(one(C,rng.choice(np.setdiff1d(flat,C),m,False),H[h],up,down))
        x=np.array(x,float);r=100*up/(1+up);t.append(f'{"+10%" if up else "nothing"}: coins on {x[:,0].mean():.2f}% (right {r:.2f}) error {abs(x[:,0]-r).mean():.2f} clear {int(x[:,1].sum())}/200')
    print(f'{h} before, {n} against {m} |',' | '.join(t),flush=True)
