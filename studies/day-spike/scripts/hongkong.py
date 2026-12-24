"""HKUST rooftop PV 2021-23 (CC0, doi 10.5061/dryad.m37pvmd99, zenodo 10909062). Daily kWh vs PUBLIC NASA POWER sunshine at the campus."""
import sys, zipfile, json, pickle, numpy as np, pandas as pd
src = sys.argv[1]; z = zipfile.ZipFile(f'{src}/dataset.zip'); out = []
pw = json.load(open(f'{src}/power_hk.json'))['properties']['parameter']['ALLSKY_SFC_SW_DWN']
for n in z.namelist():
    if 'Site level' not in n or not n.endswith('.csv'): continue
    a = pd.read_csv(z.open(n)); a['t'] = pd.to_datetime(a.Time); a = a.drop_duplicates('t').sort_values('t'); a = a[(a.t.dt.year >= 2021) & (a.t.dt.year <= 2023)]
    g = [c for c in a.columns if c.startswith('generation')]; p = [c for c in a.columns if 'power' in c.lower()]
    step = a.t.diff().dt.total_seconds().median() / 3600
    a['k'] = a[g[0]] if g else a[p[0]] * step / 1000
    h = a.t.dt.hour; a['d'] = a.t.dt.strftime('%Y%m%d')
    cov = a[(h >= 7) & (h < 17)].groupby('d').k.count() / (10 / step)
    t = pd.DataFrame({'kwh': a.groupby('d').k.sum(), 'cov': cov}).fillna(0); t['ghi'] = [pw.get(d, np.nan) for d in t.index]
    peak = (a[p[0]].quantile(0.999) / 1000) if p else float(a.k.quantile(0.999) / step)
    out.append((n.rsplit('/', 1)[1][:-4], step, list(a.columns[:4]), float(peak), t))
pickle.dump(out, open(f'{src}/daily.pkl', 'wb'))
for n, s, c, k, t in out: print(f'{n[:42]:42s} step {s*60:.0f}m peak {k:.1f} kW days {len(t)} complete {(t["cov"]>.9).sum()} kWh/kW/d {t.kwh[t["cov"]>.9].mean()/k:.2f} {c[1:3]}')
