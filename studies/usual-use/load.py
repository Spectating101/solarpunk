"""Homes (kWh per hour, local standard time UTC+10), temperature on the same clock, and spare-hour masks of the three page sites laid over by date."""
import json,subprocess,datetime as D,numpy as np,pandas as pd
import os;A=os.environ['AUSGRID']+'/Solar home %s.csv';O=os.environ['TEMPS']+'/'
def homes():
    out={}
    for y,a,b in(('2011-2012','2012-01-01','2012-06-30'),('2012-2013','2012-07-01','2013-06-30')):
        d=pd.read_csv(A%y,skiprows=1);d=d[d['Consumption Category']=='GC'];c=[x for x in d.columns if ':' in x];assert len(c)==48
        d['day']=pd.to_datetime(d['date'],dayfirst=True) if y!='2011-2012' else pd.to_datetime(d['date'],dayfirst=True,format='mixed');days=pd.date_range(a,b)
        for k,g in d.groupby('Customer'):
            g=g.set_index('day');v=g[~g.index.duplicated()].reindex(days)[c].to_numpy(float);out.setdefault(k,[]).append(v.reshape(len(days),24,2).sum(2))
    U=np.array([np.concatenate(v) for v in out.values() if len(v)==2]);return U[~np.isnan(U).any((1,2))]
IDX=pd.date_range('2012-01-01','2013-06-30 23:00',freq='h',tz='Etc/GMT-10')
def temp():
    s=[]
    for y in(2012,2013):
        h=json.load(open(f'{O}t{y}.json'))['hourly'];s.append(pd.Series(h['temperature_2m'],pd.to_datetime(h['time'],utc=True)))
    return pd.concat(s).tz_convert('Etc/GMT-10').reindex(IDX).interpolate().bfill()
def masks():
    M=json.loads(subprocess.run(['node','--input-type=module','-e','''import * as M from "../../spend.js";import h from "../../wind-hard.js";import u from "../../wind-usual.js";const o={};for(const S of [M.windSite(h,"Viking"),M.windSite(u,"Lochluichart"),M.solar]){const a=Array.from({length:365},()=>Array(24).fill(0));S.free.forEach((f,i)=>{const t=new Date((S.t0+i*S.step*3600)*1000),k=Math.floor((t-Date.UTC(2025,11,1))/864e5);if(k>=0&&k<365&&f>0.05)a[k][t.getUTCHours()]=1});o[S.id]=a}console.log(JSON.stringify(o))'''],capture_output=True,text=True,check=True).stdout)
    r={}
    for k,m in M.items():
        y=np.roll(np.array(m,bool),(D.date(2025,12,1)-D.date(2025,7,1)).days,0) # 1 July to 30 June
        r[k]=np.concatenate([y[-182:],y]) # and the same pattern for the lead-in, January to June 2012
    return r
