import sys;from versions import *
d=Data(sys.argv[1],0);R=cases(d,150,1);print('half A. error in coins, points of use in cheap hours: average size (average, signed)')
for v in NAMES: print(f'{v:18}',' | '.join(f'{c} {abs(R[c][v][:,0]).mean():5.2f} ({R[c][v][:,0].mean():+5.2f})' for c in R),'| all',round(np.mean([abs(R[c][v][:,0]).mean() for c in R]),2))
rng=np.random.default_rng(5);P=np.flatnonzero(d.tou);F=rng.permutation(np.flatnonzero(~d.tou));J,G=F[:len(F)//2],F[len(F)//2:]
o,u=nets(d,P,J);print('priced homes, judged by flat homes kept apart:',round(100*o['before'].sum()/(u.sum()-o['before'].sum()),1),'% extra; own',round(100*o['own'].sum()/(u.sum()-o['own'].sum()),1))
E={v:[] for v in NAMES}
for _ in range(100):
    C=rng.choice(P,50,False);K=rng.choice(G,200,False);o,u=nets(d,C,K,match(d,C,G,4));t,_=nets(d,C,J)
    for v in NAMES: E[v].append((100*o[v].sum()/(u.sum()-o[v].sum()),100*t['before'].sum()/(u.sum()-t['before'].sum())))
for v in NAMES: x=np.array(E[v]);print(f'{v:18} groups of 50 priced: extra {x[:,0].mean():5.1f}% spread {x[:,0].std():4.1f} | judged {x[:,1].mean():4.1f}% | gap {abs(x[:,0]-x[:,1]).mean():4.1f}')
