"""Both spike rules on one site's daily readings. THEIRS: a common rolling rule, reading > 3x mean of the previous five
readings. SUN: kWh per unit of that day's sunshine > K x the site's own median over its previous 30 usable days.
K was frozen on Sydney 2010-11 before any tropical data was opened."""
import numpy as np
K = 2.52
MULT = (2, 3, 5, 10)
def theirs(v):
    out = np.zeros(len(v))
    for i in range(5, len(v)):
        a = v[i-5:i].mean()
        if a > 0: out[i] = v[i] / a
    return out
def sun(v, g, cap):
    out = np.zeros(len(v)); r = np.where(g > 0, v / np.where(g > 0, g, 1), np.nan)
    for i in range(30, len(v)):
        w = r[i-30:i]; w = w[np.isfinite(w)]
        if len(w) >= 15 and np.isfinite(r[i]):
            m = np.median(w)
            if m > 0.1 * cap: out[i] = r[i] / m
    return out
def one_site(v, g, cap, seed):
    v, g = np.asarray(v, float), np.asarray(g, float)
    t, s = theirs(v), sun(v, g, cap)
    res = {'days': len(v), 'theirs_flags': int((t > 3).sum()), 'sun_flags': int((s > K).sum()), 'spikes': []}
    rng = np.random.default_rng(seed)
    ok = [i for i in range(30, len(v)) if g[i] > 0 and v[i] > 0]
    for i in rng.choice(ok, size=min(25, len(ok)), replace=False):
        for k in MULT:
            e = v.copy(); e[i] *= k; lo = max(0, i-31)
            res['spikes'].append((k, bool(e[i] / max(v[i-5:i].mean(), 1e-12) > 3), bool(sun(e[lo:i+1], g[lo:i+1], cap)[-1] > K)))
    return res
def report(name, rows):
    n = len(rows); d = sum(r['days'] for r in rows); p = lambda f: 100 * sum(map(f, rows)) / n
    print(f"{name}: {n} sites, {d} site-days | sites with a false flag: theirs {p(lambda r: r['theirs_flags']>0):.1f}%  sun {p(lambda r: r['sun_flags']>0):.1f}%"
          f" | flags per 1000 days: theirs {1000*sum(r['theirs_flags'] for r in rows)/d:.2f}  sun {1000*sum(r['sun_flags'] for r in rows)/d:.2f}")
    for k in MULT:
        s = [x for r in rows for x in r['spikes'] if x[0] == k]
        print(f"   x{k}: caught theirs {100*sum(x[1] for x in s)/len(s):.1f}%  sun {100*sum(x[2] for x in s)/len(s):.1f}%")
