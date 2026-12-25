"""Daily files -> one array per unit: cash (pounds) and accepted volume (MWh, positive = switched off) for 2 x 17,520 half-hours, UTC."""
import json,glob,os,sys,datetime as D
import numpy as np
from zoneinfo import ZoneInfo
Z=ZoneInfo('Europe/London');U=D.timezone.utc;T0=D.datetime(2024,12,1,tzinfo=U);N=730*48;C={};V={};O={}
fs=sorted(glob.glob('days/*.json'))
for f in fs:
    y,m,d=map(int,os.path.basename(f)[:10].split('-'));b=int((D.datetime(y,m,d,tzinfo=Z).astimezone(U)-T0).total_seconds()//1800);j=json.load(open(f))
    for u,s,c in j['cash']:
        i=b+s-1
        if 0<=i<N: C.setdefault(u,np.zeros(N))[i]+=c
    for u,s,v,t in j['vol']:
        i=b+s-1
        if t=='Tagged' and 0<=i<N: V.setdefault(u,np.zeros(N))[i]-=v
np.savez_compressed('settle.npz',units=np.array(sorted(set(C)|set(V))),cash=np.array([C.get(u,np.zeros(N)) for u in sorted(set(C)|set(V))],dtype='f4'),vol=np.array([V.get(u,np.zeros(N)) for u in sorted(set(C)|set(V))],dtype='f4'))
print('days',len(fs),'units',len(set(C)|set(V)))
