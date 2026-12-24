import csv,json,sys,numpy as np,datetime as dt
y,O,A=sys.argv[1:4]; A+='/'  # year, output folder, Ausgrid folder
c=json.load(open(A+'context/CONTEXT.json')); rows={}
def day(s):
    for f in ('%d-%b-%y','%d/%m/%Y','%d-%b-%Y'):
        try: return dt.datetime.strptime(s,f).date()
        except ValueError: pass
    raise ValueError(s)
cap={}
with open(A+f'Solar home {y}.csv',encoding='latin1') as f:
    r=csv.reader(f); next(r); next(r)
    for l in r:
        if len(l)<53 or l[3]!='GG': continue
        cap[l[0]]=float(l[1]); rows.setdefault(l[0],{})[day(l[4])]=[float(x or 'nan') for x in l[5:53]]
d0=dt.date(int(y[:4]),7,1); n=(dt.date(int(y[5:]),7,1)-d0).days; D=[d0+dt.timedelta(i) for i in range(n)]
ids=sorted(rows,key=int); V=np.full((len(ids),n,48),np.nan,'f4'); G=np.full((len(ids),n),np.nan,'f4'); cell=[]
for i,k in enumerate(ids):
    ce=c['postcodes'][c['customers'][k]]['cell']; cell.append(ce); irr=c['cells'][ce]['daily_kwh_m2']
    for j,d in enumerate(D):
        if d in rows[k]: V[i,j]=rows[k][d]
        G[i,j]=irr.get(d.strftime('%Y%m%d'),np.nan)
np.savez(O+f'/syd_{y}.npz',ids=np.array(ids),cap=np.array([cap[k] for k in ids]),cell=np.array(cell),month=np.array([d.month for d in D]),V=V,G=G)
print(y,V.shape,'missing days',int(np.isnan(V[:,:,0]).sum()))
