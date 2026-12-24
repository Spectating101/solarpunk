"""Checks chosen after seeing the result. usage: after.py DIR Tariffs.xlsx"""
import sys
import numpy as np,pandas as pd
H,T=sys.argv[1:3];L=[x.split() for x in open(H+'/homes.txt')];tou=np.array([x[1]=='ToU' for x in L]);U=np.memmap(H+'/use.bin',dtype='int32',mode='r').reshape(len(L),-1);I=pd.date_range('2012-07-01',periods=U.shape[1],freq='30min')
t=pd.read_excel(T);t.columns=['t','p'];p=pd.Series(t.p.values,pd.to_datetime(t.t)).reindex(I).fillna('Normal').to_numpy()
kd=np.where(I.dayofweek>=5,48,0)+I.hour*2+I.minute//30;yr=I.year.to_numpy();mo=I.month.to_numpy()
rng=np.random.default_rng(2)
for name,ms in(('Nov-Dec',(11,12)),('Sep-Dec',(9,10,11,12)),('Jul-Dec',(7,8,9,10,11,12))):
    A=np.isin(mo,ms)&(yr==2012);B=np.isin(mo,ms)&(yr==2013);W=np.flatnonzero(A|B);X=U[:,W];keep=(X<0).sum(1)<=48;X=np.where(X[keep]<0,0,X[keep]).astype('float32');k=tou[keep]
    g=np.where(A[W],0,np.select([p[W]=='Low',p[W]=='High'],[1,2],3));c=g*96+kd[W];M=np.zeros((len(W),384),'float32');M[np.arange(len(W)),c]=1;S=X@M
    def f(P,F):
        a,b=S[P].mean(0,dtype=float),S[F].mean(0,dtype=float);r=a[:96]/b[:96];return [100*(a[i*96:i*96+96].sum()/(b[i*96:i*96+96]*r).sum()-1) for i in(1,3)]
    P,F=np.flatnonzero(k),np.flatnonzero(~k);bs=np.array([f(rng.choice(P,len(P)),rng.choice(F,len(F))) for _ in range(300)]);x=f(P,F)
    print(f'{name}: same homes, same months, 2012 against 2013. priced {len(P)} flat {len(F)} | low hours {x[0]:.1f}% ({np.percentile(bs[:,0],2.5):.1f} to {np.percentile(bs[:,0],97.5):.1f}) | normal hours {x[1]:.1f}% ({np.percentile(bs[:,1],2.5):.1f} to {np.percentile(bs[:,1],97.5):.1f})',flush=True)
