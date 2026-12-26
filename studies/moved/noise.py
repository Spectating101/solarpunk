"""How noisy are real groups? Day-to-day wobble of the ratio between two groups of 250 flat homes on quiet days (half A). Used to make the page's made-up homes about as noisy."""
import sys,numpy as np
from shift import *
z=np.load(sys.argv[1]);Y=z['Y'][(z['half']==0)&~z['tou']][:,122*24:];q=np.flatnonzero(Clock(z['low'],z['high']).quiet['day'][122*24:].reshape(-1,24).all(1));rng=np.random.default_rng(1);o=[]
for _ in range(30):
    p=rng.permutation(len(Y));a,b=(Y[p[i:i+250]].sum(0,dtype=float).reshape(-1,24)[q].sum(1) for i in(0,250));r=np.log(a/b);o.append(np.std(np.diff(r))/2**.5)
print('daily ratio wobble',round(100*np.mean(o),2),'%');t=Y.sum(1);print('spread of home size (sd of log)',round(float(np.std(np.log(t[t>0]))),2))
