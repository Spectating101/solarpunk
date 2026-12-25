"""How far could the money lay a cable? Whole farm (not a 10 MW share), everything paid back in five years.
SSEN (Southern Electric) connection charges v1.47, April 2026: 11 kV cable in unmade ground 147 to 197 pounds a metre. Cable only."""
import sys;
import numpy as np,where as W
H=W.H;k=W.ann(5)+.02
def whole(n,mw,heat=45,cap=150,year=1):
    us=W.FF.F[n][0];X=[W.unit(u) for u in us];off=sum(x[0] for x in X);made=sum(x[1] for x in X);s=slice(H,None)
    c=sum((W.cash[W.ix[u]][s] for u in us if u in W.ix),np.zeros(H));v=sum((np.maximum(W.vol[W.ix[u]][s],0) for u in us if u in W.ix),np.zeros(H));pay=c.sum()/v.sum()
    p=np.clip(np.where(v>.01,c/np.maximum(v,.01),pay),-500,2000);a=np.minimum(off*2,mw)/2;use=(np.minimum((off+np.where(W.pr<=0,made,0))*2,mw)/2).sum();need=max(0,(a*p).sum()/a.sum())
    # same rule as the page: the farm's price applies to every spare MWh
    g=use*(heat-need/W.GBP);return use,(g-mw*1000*cap*k)/k,g-mw*1000*cap*(W.ann(20)+.02)
D={'Viking':('Voe',3.7),'Gordonbush Extension':('Clynelish and Brora distilleries',8.8),'Dorenell':('Glenrinnes distillery',6.5),'Beinn an Tuirc 3':('Carradale',7.6),'Benbrack':('Dalmellington',8.2)}
if __name__=='__main__':
    page={'Viking':784.5,'Gordonbush Extension':658.6,'Dorenell':438.5,'Beinn an Tuirc 3':288.2,'Benbrack':133.4}
    for n,(who,km) in D.items():
        print(f"{n:22} page 3 MW beside a share: €{page[n]:.0f}k = {page[n]*W.GBP/197:.1f}-{page[n]*W.GBP/147:.1f} km | {who} {km} km")
        for mw in (3,7.5): use,room,net=whole(n,mw);print(f"      whole farm {mw:2} MW: hours {use/mw:5.0f} heat {use/1e3:5.1f} GWh  room €{room/1e3:6.0f}k = {room*W.GBP/1e3/197:4.1f}-{room*W.GBP/1e3/147:4.1f} km")
