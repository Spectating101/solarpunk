"""Do official contracts explain what the farms were paid? payment to stop = strike price minus market price, day by day.
LCCC data (CfD Register, OGL v3.0): lccc/strike.json, from the public data API."""
import sys,json,datetime as D

import numpy as np, farms as FF
z=np.load('settle.npz');ix={u:i for i,u in enumerate(z['units'])};cash,vol=z['cash'].astype(float),z['vol'].astype(float);H=17520
S=json.load(open('lccc/strike.json'));day0=D.date(2024,12,1)
mrp={}
for r in S['AAA-DOR-182']+S['AAA-BAN-189']+S['AAA-BAN-192']: mrp[r['Settlement_Date'][:10]]=float(r['Market_Reference_Price_GBP_Per_MWh'])
def strike(c,d):
    x=[(r['Settlement_Date'][:10],float(r['Strike_Price_GBP_Per_MWh'])) for r in S[c]];x=[q for q in x if q[0]<=d];return max(x)[1] if x else None
if __name__=='__main__':
    days=[str(day0+D.timedelta(i)) for i in range(730)];print('days without a reference price',sum(d not in mrp for d in days));m=np.array([mrp.get(d,np.nan) for d in days])
    for y in(0,1): print('year',y+1,'mean market reference £%.1f'%np.nanmean(m[y*365:(y+1)*365]))
    for n,c in [('Dorenell','AAA-DOR-182'),('Kype Muir','AAA-BAN-189'),('Middle Muir','AAA-BAN-192'),('Benbrack','AR5-BWI-610')]:
        us=FF.F[n][0];C=sum(cash[ix[u]] for u in us if u in ix).reshape(730,48).sum(1);V=np.maximum(sum(vol[ix[u]] for u in us if u in ix).reshape(730,48),0).sum(1);k=np.array([strike(c,d) or np.nan for d in days]);pred=k-m
        for y in(0,1):
            s=slice(y*365,(y+1)*365);g=(V[s]>1)&np.isfinite(pred[s])
            if g.sum()<20: continue
            a=C[s][g]/V[s][g];print(f"{n:12} year {y+1} days {g.sum():3} strike £{np.nanmean(k[s]):.0f}  actually paid £{C[s][g].sum()/V[s][g].sum():6.1f}  strike-market £{(pred[s][g]*V[s][g]).sum()/V[s][g].sum():6.1f}  day-by-day correlation {np.corrcoef(a,pred[s][g])[0,1]:.2f}")
