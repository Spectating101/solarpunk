"""BR-PVGen v1.1 (CC BY 4.0, doi 10.5281/zenodo.23739670). Daily kWh per plant vs on-site GHI."""
import sys, zipfile, json, pickle, numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
src = sys.argv[1]
def load(p):
    with zipfile.ZipFile(f'{src}/BR-PVGen_inverter.zip') as z, z.open(f'BR-PVGen_inverter/{p}.csv') as f:
        a = pd.read_csv(f, usecols=['datetime', 'inverter_id', 'total_active_power_w'])
    with zipfile.ZipFile(f'{src}/BR-PVGen_meteorological.zip') as z, z.open(f'BR-PVGen_meteorological/{p}.csv') as f:
        m = pd.read_csv(f, usecols=['datetime', 'ghi_irradiance_wm2', 'poa_irradiance_wm2'])
    for d in (a, m): d['t'] = pd.to_datetime(d.datetime, utc=True)
    m = m.set_index('t'); hr = m.ghi_irradiance_wm2.groupby(m.index.hour).mean(); noon = float((hr * hr.index).sum() / hr.sum()) if hr.sum() else np.nan
    shift = pd.Timedelta(hours=3 if noon > 13.5 else 0)   # stamps in UTC peak near 15h, local ones near 12h
    ninv = a.inverter_id.nunique(); a['d'] = (a.t - shift).dt.date; a['h'] = (a.t - shift).dt.hour
    day = a[(a.h >= 6) & (a.h < 18)]
    cov = day.groupby('d').total_active_power_w.count() / (48 * ninv)
    kwh = a.groupby('d').total_active_power_w.sum() * 0.25 / 1000
    ml = m.copy(); ml['d'] = (ml.index - shift).date; ml['h'] = (ml.index - shift).hour
    gc = ml[(ml.h >= 6) & (ml.h < 18)].groupby('d').ghi_irradiance_wm2.count() / 48
    ghi = ml.groupby('d').ghi_irradiance_wm2.sum() * 0.25 / 1000
    t = pd.DataFrame({'kwh': kwh, 'cov': cov, 'ghi': ghi, 'gcov': gc}).fillna(0)
    peak = a.groupby('t').total_active_power_w.sum().quantile(0.999) / 1000
    return p, noon, ninv, float(peak), t
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex: out = list(ex.map(load, [f'PS_{i:03d}' for i in range(1, 52)]))
    pickle.dump(out, open(f'{src}/daily.pkl', 'wb'))
    for p, noon, n, peak, t in out: print(p, f'noon {noon:.1f} inv {n} peak {peak:.0f} kW days {len(t)} complete {((t["cov"]>.95)&(t.gcov>.95)).sum()} kWh/kW/d {t.kwh[t["cov"]>.95].mean()/peak:.2f} ghi {t.ghi[t.gcov>.95].mean():.2f}')
