import warnings,sys,time;warnings.filterwarnings('ignore')
from load import *
from multiprocessing import Pool
from opendsm.drmeter import CaltrackDRModel as Mo,CaltrackDRBaselineData as B,CaltrackDRReportingData as R
rng=np.random.default_rng(20261224);U=homes();P=rng.permutation(len(U))[:200];T=temp();M=masks();S0=IDX.get_loc('2012-07-01 00:00:00+10:00')
def job(a):
    site,h,starts,LB=a;m=M[site].ravel();s=pd.Series(U[h].ravel(),IDX);out=np.full(8760,np.nan)
    for i,j in zip(starts,starts[1:]):
        try:
            tr=pd.DataFrame({'observed':s.where(~m).iloc[i-LB:i],'temperature':T.iloc[i-LB:i]});r=pd.DataFrame({'observed':s.iloc[i:j],'temperature':T.iloc[i:j]})
            out[i-S0:j-S0]=Mo().fit(B(tr,True)).predict(R(r,True)).predicted.reindex(IDX[i:j]).to_numpy()
        except Exception as e: print('fail',site,h,i,repr(e)[:120],flush=True)
    return site,h,out
if __name__=='__main__':
    mon=[IDX.get_loc(x) for x in pd.date_range('2012-07-01','2013-06-01',freq='MS',tz='Etc/GMT-10')]+[len(IDX)];wk=list(range(S0,len(IDX),168))+[len(IDX)]
    if sys.argv[1]=='weekly': J=[(k,h,wk,1440) for k in ('Lochluichart','solar') for h in P[:20]];f='weekly2.npz'
    else: J=[(s,h,mon,4320 if sys.argv[1]=='long' else 1440) for s in M for h in (P[:100] if sys.argv[1]=='long' else P)];f=sys.argv[1]+'.npz'
    t=time.time();E={k:np.full((200,8760),np.nan) for k in M};pos={h:i for i,h in enumerate(P)}
    with Pool(5) as p:
        for n,(s,h,o) in enumerate(p.imap_unordered(job,J)):
            E[s][pos[h]]=o
            if n%50==0: print(n,len(J),round(time.time()-t),flush=True)
    np.savez_compressed(f,P=P,**E);print('done',round(time.time()-t))
