import where as W,farms as F,numpy as np,datetime as D
z=W.z;t0=D.date(2024,12,1);a=(D.date(2025,1,1)-t0).days*48;b=(D.date(2026,1,1)-t0).days*48
print('ALL wind units, calendar 2025: £m',round(W.cash[:,a:b].sum()/1e6,1),'GWh',round(np.maximum(W.vol[:,a:b],0).sum()/1e3),'(published: £363m GB, 10,068 GWh Scottish)')
print('OFFSHORE paid £/MWh:',{n:round(sum(W.cash[W.ix[u]][W.H:].sum() for u in us if u in W.ix)/max(1e-9,sum(np.maximum(W.vol[W.ix[u]][W.H:],0).sum() for u in us if u in W.ix)),1) for n,us in F.SEA.items()})
R=[r for r in W.all_farms() if r['off']>=1];n=len(R);cnt=lambda k,t:sum((r[k][t] or -1)>0 for r in R)
print('farms',n,'A',cnt('j2','A'),'B',cnt('j2','B'),'C',cnt('j2','C'),'old',sum(r['scheme']=='old subsidy' for r in R))
B=[r['name'] for r in R if r['j2']['B']>0];C=[r['name'] for r in R if (r['j2']['C'] or -1)>0];print(B,C)
g=sum(r['off'] for r in R);print('GWh onshore',round(g),'in B farms',round(sum(r['off'] for r in R if r['name'] in B)),'in B or C',round(sum(r['off'] for r in R if r['name'] in B+C)))
o=[r['y2']['need'] for r in R if r['scheme']=='old subsidy'];q=[r['y2']['need'] for r in R if r['scheme']!='old subsidy'];print('paid old: min/med/max',np.percentile(o,[0,50,100]).round(1),'others',np.percentile(q,[0,50,100]).round(1),'all median',round(np.median(o+q),1),len(o),len(q))
two=[r for r in R if r['v1']['use']/3>50 and r['vol1']>5]
for t in 'AB': p=[r for r in two if r['jv1'][t]>0];print('earlier year pass',t,len(p),'of',len(two),'still pass later (same volume basis)',sum(r['jv2'][t]>0 for r in p),[r['name'] for r in p if r['jv2'][t]<=0])
print('volume basis later year B',[r['name'] for r in R if r['jv2']['B']>0])
for heat in(30,35,45,60):
    for cap in(150,300,600):
        S=W.all_farms(heat=heat,cap=cap);S=[r for r in S if r['off']>=1];print(f'heat {heat} boiler {cap}: A',sum(r['j2']['A']>0 for r in S),'B',sum(r['j2']['B']>0 for r in S),[r['name'] for r in S if r['j2']['B']>0] if cap==600 else '')
k=W.ann(20)+.02
print('room for cable, land, works after paying farm in full, euro m:',{r['name']:round(r['j2']['B']/k/1e6,2) for r in R if r['j2']['B']>0})
print('if old farms were paid like the newer median:',sum(r['y2']['use']*45-r['y2']['a']*np.median(q)/W.GBP-3000*150*k>0 for r in R if r['scheme']=='old subsidy'))
for mw in(1,2,5,8):
    c=0
    for n_,(us,ref) in F.F.items():
        r=W.farm(us,mw=mw);c+=W.judge(r['y2'],2,mw=mw)['B']>0 and r['off']>=1
    print('size',mw,'B passes',c)
