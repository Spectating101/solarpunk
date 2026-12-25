"""Where does a 3 MW boiler pay? Three tests per farm, two years. See PLAN.md."""
import sys,json,datetime as D
import numpy as np, analyse as A, farms as FF
GBP=.8367;HEAT=45;CAP=150;CERT=.9*69.34;H=17520;pr=np.array(json.load(open('price.json'))['price']);z=np.load('settle.npz');ix={u:i for i,u in enumerate(z['units'])};cash,vol=z['cash'].astype(float),z['vol'].astype(float)
K={r['u']:r for r in A.R};REPD={int(r['Ref ID']):r for r in json.load(open('repd_wind.json'))}
ann=lambda n:.07/(1-1.07**-n)
def unit(u):
    r=K[u];w=np.load(f'../wind/raw/{u}.npz');pn,d,q=w['pn'],w['down'],w['metered'];off=np.maximum(np.where(d>0,pn*r['k']-(pn-d),0),0);made=np.where(np.isnan(q),np.maximum(pn-d,0),np.maximum(q,0));return off,made,r
def farm(us,mw=3,heat=HEAT):
    X=[unit(u) for u in us];cap=sum(x[2]['cap'] for x in X);off=sum(x[0] for x in X);made=sum(x[1] for x in X);s=10/cap
    c=[sum(cash[ix[u]][y*H:(y+1)*H] for u in us if u in ix)+np.zeros(H) for y in(0,1)];v=[sum(np.maximum(vol[ix[u]][y*H:(y+1)*H],0) for u in us if u in ix)+np.zeros(H) for y in(0,1)]
    v1k=sum(np.maximum(vol[ix[u]][:H],0)*x[2]['k'] for u,x in zip(us,X) if u in ix)+np.zeros(H);v2k=sum(np.maximum(vol[ix[u]][H:],0)*x[2]['k'] for u,x in zip(us,X) if u in ix)+np.zeros(H)
    out=dict(cap=cap,off=off.sum()/1e3,share=off.sum()/(off.sum()+made.sum()),vol2=v[1].sum()/1e3,vol1=v[0].sum()/1e3,cash2=c[1].sum()/1e6,cash1=c[0].sum()/1e6)
    def run(o,extra,y):
        pay=c[y].sum()/v[y].sum() if v[y].sum()>0 else np.nan;p=np.where(v[y]>.01,c[y]/np.maximum(v[y],.01),pay);p=np.clip(p,-500,2000)
        a=np.minimum(o*2*s,mw)/2;e=np.minimum((o*2+extra*2)*s,mw)/2-a;use=(a+e).sum();return dict(pay=pay,use=use,a=a.sum(),need=(a*p).sum()/max(a.sum(),1e-9))
    y2=run(off,np.where(pr<=0,made,0),1);v2=run(v2k,0,1);v1=run(v1k,0,0);out.update(y2=y2,v2=v2,v1=v1);return out
def judge(r,y,mw=3,heat=HEAT,cap=CAP,left=None):
    cost=lambda n:mw*1000*cap*(ann(n)+.02);A_=r['use']*heat-cost(20);B=A_-r['a']*r['need']/GBP
    C=None if not left or left<1 else r['use']*heat-r['a']*(r['need']-CERT)/GBP-cost(min(20,left))
    return dict(A=A_,B=B,C=C,be=heat-cost(20)/r['use'] if r['use']>0 else -9e9)
# Subsidy years: stations accredited before 26 June 2008 are supported to March 2027, later ones for 20 years, none past March 2037.
def about(ref):
    if ref is None: return dict(open=None,scheme='unknown',left=None)
    x=REPD[ref];d,m,y=map(int,x['Operational'].split('/'));op=D.date(y,m,d);cfd=bool(x['CfD Allocation Round'].strip());old=op<=D.date(2019,3,31) and not cfd
    end=D.date(2027,3,31) if op<D.date(2008,6,26) else min(D.date(op.year+20,op.month,1),D.date(2037,3,31));return dict(open=str(op),scheme='new contract' if cfd else 'old subsidy' if old else 'none found',left=(end-D.date(2026,12,1)).days/365.25 if old else None,xy=(int(x['X-coordinate']),int(x['Y-coordinate'])),mw=float(x['Installed Capacity (MWelec)']))
def all_farms(**k):
    R=[]
    for n,(us,ref) in FF.F.items():
        r=farm(us);a=about(ref);R.append(dict(name=n,units=us,**r,**a,j2=judge(r['y2'],2,left=a['left'],**k),jv2=judge(r['v2'],2,left=a['left'],**k),jv1=judge(r['v1'],1,left=a['left']+1 if a['left'] else None,**k)))
    return R
if __name__=='__main__':
    R=all_farms();R=[r for r in R if r['off']>=1];R.sort(key=lambda r:-r['j2']['be'])
    for r in R: print(f"{r['name'][:22]:22} {r['cap']:4.0f}MW off {r['off']:4.0f}GWh {r['share']:4.0%} h {r['y2']['use']/3:5.0f} BE€{r['j2']['be']:6.1f} paid £{r['y2']['need']:6.1f} (yr1 £{r['v1']['need']:6.1f}) {r['scheme']:12} {r['open'] or '-':10} A{r['j2']['A']/1e3:7.0f} B{r['j2']['B']/1e3:7.0f} C{'      -' if r['j2']['C'] is None else format(r['j2']['C']/1e3,'7.0f')} | yr1 h {r['v1']['use']/3:5.0f} A{r['jv1']['A']/1e3:6.0f} B{r['jv1']['B']/1e3:6.0f} C{'     -' if r['jv1']['C'] is None else format(r['jv1']['C']/1e3,'6.0f')} | vol/ours {r['vol2']/max(r['off'],.1):.2f}")
    json.dump(R,open('where.json','w'),default=float)
