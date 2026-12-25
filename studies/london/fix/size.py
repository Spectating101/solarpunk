"""How large must a claim be? Also the chance test: redraw the homes 200 times; "clear" if extra use is above zero in at least 97.5%. usage: size.py FIX.npz HALF SEED"""
import sys;from versions import *
d=Data(sys.argv[1],int(sys.argv[2]));rng=np.random.default_rng(int(sys.argv[3]));flat=np.flatnonzero(~d.tou);P=np.flatnonzero(d.tou)
lowk=d.lowt
def net(wc,C,wk,K,up,down):
    """Rows of weights in, monthly smaller-of-two out."""
    c=wc@lowk[C]*(1+up);own=c-wc@d.ownu[C]*(1-down);r=(wc@d.before[C])/(wk@d.before[K]);kl=(wk@d.low[K].reshape(len(K),-1)).reshape(len(wk),12,48);bef=c-np.einsum('bms,bs->bm',kl,r);return np.minimum(own,bef),bef,c
def one(C,K,up=0,down=0,B=200):
    wc=np.r_[np.ones((1,len(C))),rng.multinomial(len(C),np.full(len(C),1/len(C)),B)];wk=np.r_[np.ones((1,len(K))),rng.multinomial(len(K),np.full(len(K),1/len(K)),B)];s,b,c=net(wc,C,wk,K,up,down);t=s.sum(1);n=100*t/(c.sum(1)-t);return 100*np.maximum(s[0],0).sum()/c[0].sum(),n[0],(t[1:]>0).mean()>=.975
for n,m in((50,200),(50,600),(150,600),(300,900)):
    for name,src,up,down in(('nothing offered',flat,0,0),('+5% planted, -3% ordinary',flat,.05,.03),('+10% planted, -3% ordinary',flat,.10,.03),('priced homes',P,0,0)):
        x=[]
        for _ in range(100 if n<=50 else 40):
            C=rng.choice(src,n,False);x.append(one(C,rng.choice(np.setdiff1d(flat,C),m,False),up,down))
        x=np.array(x,float);print(f'{n:3} homes against {m}: {name:27} coins on {x[:,0].mean():5.2f}% of use (right {100*up/(1+up):.2f}) error {abs(x[:,0]-100*up/(1+up)).mean():.2f} | extra {x[:,1].mean():5.2f}% | clear {int(x[:,2].sum())} of {len(x)}',flush=True)
