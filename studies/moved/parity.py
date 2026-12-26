"""Does the page's code give the study's numbers? Writes homes for parity.mjs. usage: parity.py shift.npz OUT"""
import sys,json,numpy as np
from shift import *
z=np.load(sys.argv[1]);O=sys.argv[2];rng=np.random.default_rng(3);ok=np.flatnonzero((z['half']==0)&~z['tou']);p=rng.permutation(ok);c=Clock(z['low'],z['high']);v='24h, smooth';Y=z['Y'];out={}
tou=np.flatnonzero(z['tou']);out['real']=(tou[:250],p[:300])
r={}
for k,(a,b) in out.items():
    e,t,u=split(c,Y[a].sum(0,dtype=float),Y[b].sum(0,dtype=float),v);r[k]=[e,t,u];Y[a].astype('<f4').tofile(f'{O}/{k}.a');Y[b].astype('<f4').tofile(f'{O}/{k}.b')
json.dump(dict(answers=r,n=int(c.n),spare=z['low'].astype(int).tolist(),dear=z['high'].astype(int).tolist()),open(O+'/parity.json','w'))
