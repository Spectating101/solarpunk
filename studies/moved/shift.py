"""The method. Everything works on two hourly sums: C (homes with the offer) and K (homes without)."""
import numpy as np
VERSIONS=['year','day','24h','24h, smooth']
class Clock:
    """Which hours count as spare, nearby and quiet. Hours run from 1 Sep 2012, midnight."""
    def __init__(s,low,high,reach=24):
        n=len(low);s.n=n;s.low=low;s.high=high;d=np.arange(n)//24;s.day=d;hour=np.arange(n)%24;wk=((d+5)%7>=5)  # 1 Sep 2012 was a Saturday
        s.y13=np.arange(n)>=122*24;s.k48=hour+24*wk;s.hour=hour;plain=~low&~high
        lowday=np.bincount(d,low)>0;quietday=np.bincount(d,low|high)==0
        near=np.zeros(n,bool)
        for i in np.flatnonzero(low): near[max(0,i-reach):i+reach+1]=True
        near&=plain&s.y13;s.near={'year':plain&s.y13,'day':plain&lowday[d]&s.y13,'24h':near,'24h, smooth':near}
        q=quietday[d]&s.y13;s.quiet={'day':q,'24h':q&~near,'24h, smooth':q&~near}
        s.before=~s.y13
def ratio(c,C,K,v):
    """C/K for each hour, from quiet hours of the same kind."""
    if v=='year':
        a,b=(np.bincount(c.k48[c.before],x[c.before],48) for x in(C,K));return (a/b)[c.k48]
    key=c.hour if v=='24h, smooth' else c.k48;m=key.max()+1;q=c.quiet[v];D=c.n//24;A,B=(np.zeros((D+1,m)) for _ in range(2))
    for M,x in((A,C),(B,K)): np.add.at(M,(c.day[q]+1,key[q]),x[q])
    A=A.cumsum(0);B=B.cumsum(0);lo=np.maximum(c.day-28,0);hi=np.minimum(c.day+29,D);return (A[hi,key]-A[lo,key])/np.maximum(B[hi,key]-B[lo,key],1e-9)
def split(c,C,K,v):
    """extra in spare hours, amount taken from nearby hours, usual in spare hours (all in Wh)."""
    u=K*ratio(c,C,K,v);s=c.low&c.y13;e=C-u;return e[s].sum(),-e[c.near[v]].sum(),u[s].sum()
def moved(e,t): return float(np.clip(t/e,0,1)) if e>0 else np.nan
def plant(c,Y,who,up,share,rng,reach=24):
    """Add `up` to cheap-hour use, all of it in a third of the homes, and take `share` of it from ordinary hours within `reach`. Returns the changed sum."""
    C=Y[who].sum(0,dtype=float);R=Y[rng.choice(who,max(1,len(who)//3),False)].sum(0,dtype=float);s=c.low&c.y13;k=up*C[s].sum()/R[s].sum();add=np.where(s,R*k,0);C=C+add;plain=~c.low&~c.high&c.y13
    if share:
        i=np.flatnonzero(s);runs=np.split(i,np.flatnonzero(np.diff(i)>1)+1)
        for r in runs:
            w=np.arange(max(122*24,r[0]-reach),min(c.n,r[-1]+reach+1));w=w[plain[w]]
            if len(w): C[w]-=share*add[r].sum()*R[w]/R[w].sum()
    return C
