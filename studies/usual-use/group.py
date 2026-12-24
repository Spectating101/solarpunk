from compare import *
rng=np.random.default_rng(5);Gs=[rng.choice(100,50,False) for _ in range(200)]
for k in M:
    E,s=repair(k,z[k]);m=mf[k][S0:];B=ours(M[k]);ok=~np.isnan(B[0])&m&s;b=np.nan_to_num(B);print('\n'+k)
    for n,u in {'ours':b[C],'ours + 100':b[C]*ratio(b,ok),'OpenDSM':E[C],'OpenDSM + 100':E[C]*ratio(E,ok)}.items():
        f=[];c=[]
        for g in Gs:
            x=np.where(ok,X[C][g],0).sum(0);v=np.where(ok,u[g],0).sum(0)
            net=lambda y:sum(max(0,(y-v)[month==j].sum()) for j in range(1,13))
            f.append(net(x)/x.sum());c.append(net(1.31*x)/(.31*x.sum()))
        print(f"  {n:15s} false {100*np.mean(f):4.1f}% (worst twentieth {100*np.quantile(f,.95):4.1f}%)  credit {100*np.mean(c):4.0f}% ({100*np.quantile(c,.05):.0f}-{100*np.quantile(c,.95):.0f})")
