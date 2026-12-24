"""Prepare hourly arrays and the control-group answer. usage: test.py DIR (use.bin, homes.txt from pack.c) Tariffs.xlsx OUTDIR"""
import sys,json
import numpy as np,pandas as pd
H,T,O=sys.argv[1:4];L=[x.split() for x in open(H+'/homes.txt')];ids=np.array([x[0] for x in L]);tou=np.array([x[1]=='ToU' for x in L]);U=np.memmap(H+'/use.bin',dtype='int32',mode='r').reshape(len(ids),-1);I=pd.date_range('2012-07-01',periods=U.shape[1],freq='30min')
t=pd.read_excel(T);t.columns=['t','p'];p=pd.Series(t.p.values,pd.to_datetime(t.t)).reindex(I).fillna('Normal').to_numpy();low,high=p=='Low',p=='High'
W=(I>='2012-11-01')&(I<'2014-01-01');gaps=(U[:,W]<0).sum(1);full=gaps==0
print('homes',len(ids),'priced',tou.sum(),'| complete Nov 2012 to Dec 2013: priced',(full&tou).sum(),'flat',(full&~tou).sum(),'| up to 48 gaps: priced',((gaps<=48)&tou).sum(),'flat',((gaps<=48)&~tou).sum())
fill=(full&tou).sum()<300 and 'complete' not in sys.argv;keep=(gaps<=48) if fill else full;print('filled' if fill else 'complete homes only')
X=U[keep].astype('float32');X[X<0]=np.nan;k=tou[keep]
slot=(I.dayofweek*48+I.hour*2+I.minute//30).to_numpy()
if fill:
    for r in X:
        n=np.isnan(r)&W
        if n.any():
            for s in np.unique(slot[n]): r[n&(slot==s)]=np.nanmean(r[W&(slot==s)])
kindofday=np.where(I.dayofweek>=5,48,0)+I.hour*2+I.minute//30;y13=(I>='2013-01-01')&(I<'2014-01-01');h2=(I<'2013-01-01')
# Sums and counts per home for each half-hour of the day (weekday and weekend apart), in each kind of period.
sets={'low':low,'high':high,'normal':y13&~low&~high,'2012':h2};order=list(sets);col=np.full(len(I),-1);
for n,g in enumerate(order): col[sets[g]]=n*96+kindofday[sets[g]]
def tot(c):
    ok=c>=0;M=np.zeros((ok.sum(),384),'float32');M[np.arange(ok.sum()),c[ok]]=1;Z=X[:,ok];m=~np.isnan(Z);return np.where(m,Z,0)@M,m.astype('float32')@M
S,Q=tot(col);long=np.array([(col==c).sum() for c in range(384)],float)
def answer(p,f):
    a,b=(S[i].sum(0,dtype=float)/np.maximum(Q[i].sum(0,dtype=float),1) for i in(p,f));out={}
    for name,g in(('before the trial','2012'),('normal hours 2013','normal')):
        o=order.index(g)*96;r=a[o:o+96]/b[o:o+96];v=[]
        for x in('low','high','normal'): q=order.index(x)*96;w=long[q:q+96];e=(b[q:q+96]*r*w).sum();v.append(float((a[q:q+96]*w).sum()/e-1))
        out[name]=v
    return out
P,F=np.flatnonzero(k),np.flatnonzero(~k);real=answer(P,F);print('control-group answer (low, high, normal), %:',{n:[round(100*x,1) for x in v] for n,v in real.items()})
rng=np.random.default_rng(1);bs=[answer(rng.choice(P,len(P)),rng.choice(F,len(F))) for _ in range(300)];spread={n:np.percentile([100*x[n][0] for x in bs],[2.5,97.5]).round(1).tolist() for n in real};print('95% range for low:',spread)
a,c=np.nansum(X[P],0),np.nansum(X[F],0)
for d in range(-3,4): q=np.roll(low,d)&y13;g=sets['normal'];print('shift',d,'half-hours: priced/flat in low against normal',round(float(a[q].sum()/c[q].sum()/(a[g].sum()/c[g].sum())),4))
Y=X[:,W];i=np.flatnonzero(W);assert not np.isnan(Y).any()
np.rint(Y).astype('int32').tofile(O+'/half.bin');json.dump(dict(tou=k.astype(int).tolist(),low=low[W].astype(int).tolist(),high=high[W].astype(int).tolist(),hours=int(W.sum()//2),real=real,spread=spread,filled=bool(fill)),open(O+'/meta.json','w'))
