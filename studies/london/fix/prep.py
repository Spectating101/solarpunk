"""Per-home sums. usage: prep.py DIR Tariffs.xlsx OUT.npz"""
import sys,hashlib
import numpy as np,pandas as pd
H,T,O=sys.argv[1:4];L=[x.split() for x in open(H+'/homes.txt')];ids=[x[0] for x in L];tou=np.array([x[1]=='ToU' for x in L]);U=np.memmap(H+'/use.bin',dtype='int32',mode='r').reshape(len(L),-1)
a=62*48;b=a+487*48;I=pd.date_range('2012-09-01',periods=b-a,freq='30min');assert str(I[-1])=='2013-12-31 23:30:00'
X=np.asarray(U[:,a:b]);keep=(X<0).sum(1)<=48;X=X[keep].astype('float32');tou=tou[keep];ids=[i for i,k in zip(ids,keep) if k];X[X<0]=np.nan
slot=(I.dayofweek*48+I.hour*2+I.minute//30).to_numpy()
for r in X:
    n=np.isnan(r)
    for s in np.unique(slot[n]): r[n&(slot==s)]=np.nanmean(r[slot==s])
t=pd.read_excel(T);t.columns=['t','p'];p=pd.Series(t.p.values,pd.to_datetime(t.t)).reindex(I).fillna('Normal').to_numpy().reshape(-1,2)
assert (p[:,0]==p[:,1]).all(),'prices change inside an hour';p=p[:,0];Y=X.reshape(len(X),-1,2).sum(2);J=I[::2];n=len(J)
low=p=='Low';high=p=='High';y13=np.asarray(J.year==2013);s48=np.where(J.dayofweek>=5,24,0)+J.hour.to_numpy();mon=J.month.to_numpy()-1
def onehot(ok,c,k): M=np.zeros((n,k),'float32');M[np.flatnonzero(ok),c[ok]]=1;return Y@M
before=onehot(~y13,s48,48);d28=onehot(np.asarray((J>='2012-12-04')&(J<'2013-01-01')),s48,48);d56=onehot(np.asarray((J>='2012-11-06')&(J<'2013-01-01')),s48,48);lowm=onehot(low,mon*48+s48,576).reshape(-1,12,48);norm=onehot(y13&~low&~high,s48,48)
# "own": weights that turn hourly use into its ten-day usual, summed over each month's cheap hours.
W=np.zeros((n,12),'float32');known=np.zeros(n,bool)
for i in np.flatnonzero(low):
    js=[j for j in range(i-24,max(-1,i-24*60-1),-24) if j>=0 and not low[j]][:10]
    if len(js)==10: known[i]=True;W[js,mon[i]]+=.1
assert (known==low).all();ownu=Y@W;WN=np.zeros((n,12),'float32')
half=np.array([hashlib.sha256(i.encode()).digest()[-1]&1 for i in ids]);ev=np.r_[17:22,41:46]
np.savez(O,d28=d28,d56=d56,tou=tou,half=half,before=before,low=lowm,ownu=ownu,norm=norm,evening=before[:,ev].sum(1)/np.maximum(before.sum(1),1),total=before.sum(1))
print('homes',len(ids),'| priced A,B',(tou&(half==0)).sum(),(tou&(half==1)).sum(),'| flat A,B',(~tou&(half==0)).sum(),(~tou&(half==1)).sum(),'| cheap hours',low.sum())
