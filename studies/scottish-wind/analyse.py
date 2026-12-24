"""Hours a machine could run on switched-off wind. Half-hourly, 1 Dec 2025 to 30 Nov 2026 (UTC)."""
import sys,os,json,glob
import numpy as np
H=os.path.dirname(os.path.abspath(__file__));U={x['elexonBmUnit']:x for x in json.load(open(H+'/units.json'))};R=[];none=0
for f in sorted(glob.glob(H+'/raw/*.npz')):
    u=os.path.basename(f)[:-4];z=np.load(f)
    if 'none' in z: none+=1;continue
    pn,d,ins,q=z['pn'],z['down'],z['instructed'],z['metered'];cap=float(U[u]['generationCapacity'] or 0)
    free=~ins&~np.isnan(q)&(pn>0);far=free&(pn>=.3*cap/2) if cap else free   # honest forecast test on half-hours with no instruction; 'far' = windy enough to matter
    ratio=np.nansum(q[free])/pn[free].sum() if pn[free].sum()>0 else np.nan
    hr=np.nansum(q[far])/pn[far].sum() if far.sum()>=100 else ratio
    k=min(1,hr) if hr==hr else 1
    # corrected switched-off energy: what the farm would really have made (forecast x k) minus the level it was held to
    c=np.maximum(np.where(d>0,pn*k-(pn-d),0),0);n=len(d);first=np.arange(n)<182*48
    R.append(dict(u=u,name=U[u]['bmUnitName'],cap=cap,gwh=d.sum()/1e3,cgwh=c.sum()/1e3,met=np.nansum(q)/1e3,ratio=ratio,windy=hr,k=k,
      flh3=np.minimum(d,1.5).sum()/3,cflh3=np.minimum(c,1.5).sum()/3,h1=np.minimum(c[first],1.5).sum()/3,h2=np.minimum(c[~first],1.5).sum()/3,flh10=np.minimum(c,5).sum()/10,
      slice3=np.minimum(c*10/cap,1.5).sum()/3 if cap else np.nan,share=c.sum()/(c.sum()+np.nansum(q))))
if __name__=='__main__':
    print('units read',len(R)+none,'without instructions',none,'| switched off TWh raw',round(sum(r['gwh'] for r in R)/1e3,2),'corrected',round(sum(r['cgwh'] for r in R)/1e3,2),'| metered TWh',round(sum(r['met'] for r in R)/1e3,1))
    A=[r for r in R if r['cap']>=50 and r['gwh']>=1];A.sort(key=lambda r:-r['cflh3']);v=[r['cflh3'] for r in A]
    if A: print('affected',len(A),'| 3 MW machine full-load hours: median',round(np.median(v)),'quartiles',np.percentile(v,[25,75]).round(),'| raw median',round(np.median([r['flh3'] for r in A])),'| forecast ratio median all',round(np.nanmedian([r['ratio'] for r in A]),3),'windy',round(np.nanmedian([r['windy'] for r in A]),3),'| over 10% high:',sum(r['windy']<.9 for r in A))
    for r in A[:14]+A[len(A)//2-1:len(A)//2+2]: print(f"{r['name'][:26]:26} {r['cap']:.0f}MW off {r['gwh']:.0f}GWh corrected {r['cgwh']:.0f} metered {r['met']:.0f} | ratio {r['ratio']:.2f} windy {r['windy']:.2f} | 3MW h {r['flh3']:.0f}->{r['cflh3']:.0f} (Dec-May {r['h1']:.0f}, Jun-Nov {r['h2']:.0f}) 10MW-slice {r['slice3']:.0f} | share off {r['share']:.0%}")
    t=sorted(A,key=lambda r:-r['h1'])[:10];print('ten worst by Dec-May: mean hours then',round(np.mean([r['h1'] for r in t])),'after, Jun-Nov',round(np.mean([r['h2'] for r in t])),'| same ten if picked on Jun-Nov',round(np.mean(sorted([r['h2'] for r in A])[-10:])))
