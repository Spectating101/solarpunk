"""Hourly use per home. usage: prep.py DIR(use.bin, homes.txt from ../london pack.c) Tariffs.xlsx OUT.npz"""
import sys,hashlib
import numpy as np,pandas as pd
H,T,O=sys.argv[1:4];L=[x.split() for x in open(H+'/homes.txt')];ids=[x[0] for x in L];tou=np.array([x[1]=='ToU' for x in L]);U=np.memmap(H+'/use.bin',dtype='int32',mode='r').reshape(len(L),-1)
a=62*48;b=a+487*48;I=pd.date_range('2012-09-01',periods=b-a,freq='30min');X=np.asarray(U[:,a:b]);keep=(X<0).sum(1)<=48;X=X[keep].astype('float32');tou=tou[keep];ids=[i for i,k in zip(ids,keep) if k];X[X<0]=np.nan
slot=(I.dayofweek*48+I.hour*2+I.minute//30).to_numpy()
for r in X:
    n=np.isnan(r)
    for s in np.unique(slot[n]): r[n&(slot==s)]=np.nanmean(r[slot==s])
t=pd.read_excel(T);t.columns=['t','p'];p=pd.Series(t.p.values,pd.to_datetime(t.t)).reindex(I).fillna('Normal').to_numpy().reshape(-1,2);assert (p[:,0]==p[:,1]).all();p=p[:,0]
half=np.array([hashlib.sha256(i.encode()).digest()[-1]&1 for i in ids]);np.savez(O,Y=X.reshape(len(X),-1,2).sum(2),tou=tou,half=half,low=p=='Low',high=p=='High')
print('homes',len(ids),'| priced A,B',(tou&(half==0)).sum(),(tou&(half==1)).sum(),'| flat A,B',(~tou&(half==0)).sum(),(~tou&(half==1)).sum())
