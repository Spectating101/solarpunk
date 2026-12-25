"""Two attacks on the count: (1) boundary choices we made; (2) later settlement. How many of 54 pass B if each is changed?"""
import where as W,farms as F,numpy as np
R=[r for r in W.all_farms() if r['off']>=1];k=W.ann(20)+.02
def n(f): return [r['name'] for r in R if f(r)>0]
base=lambda r,pay=1,add=0,eff=1,use=1:r['y2']['use']*use*45*eff-r['y2']['a']*use*(r['y2']['need']*pay+add)/W.GBP-3*150e3*k
for t,a in [('as published',{}),('payments 10% higher',dict(pay=1.1)),('payments 25% higher',dict(pay=1.25)),('farm wants 10 pounds more',dict(add=10)),('boiler 95% efficient',dict(eff=.95)),('machine misses 10% of the hours',dict(use=.9)),('misses 25%',dict(use=.75)),('heat sold October to April only, about 25% less',dict(use=.75))]: x=n(lambda r:base(r,**a));print(t,len(x),x if len(x)<7 else '')
print('10% discount rate',len(n(lambda r:r['y2']['use']*45-r['y2']['a']*r['y2']['need']/W.GBP-3*150e3*(.1/(1-1.1**-20)+.02))),'| 5 year life',len(n(lambda r:r['y2']['use']*45-r['y2']['a']*r['y2']['need']/W.GBP-3*150e3*(W.ann(5)+.02))))
# heating season for real
for name in n(base):
    us=F.F[name][0];X=[W.unit(u) for u in us];off=sum(x[0] for x in X);cap=sum(x[2]['cap'] for x in X);import datetime as D
    m=np.array([(D.datetime(2025,12,1)+D.timedelta(minutes=30*i)).month for i in range(W.H)]);u=np.minimum(off*20/cap,3)/2;win=np.isin(m,[10,11,12,1,2,3,4]);r=next(r for r in R if r['name']==name);print(name,'share of its use in Oct-Apr',round(u[win].sum()/u.sum(),2),'left over if only then',round(u[win].sum()*(45-r['y2']['need']/W.GBP)-3*150e3*k))
