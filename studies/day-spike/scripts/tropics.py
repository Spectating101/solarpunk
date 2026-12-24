import sys, pickle, numpy as np
from rules import one_site, report, sun, theirs, K
br = pickle.load(open(sys.argv[1] + '/daily.pkl', 'rb')); hk = pickle.load(open(sys.argv[2] + '/daily.pkl', 'rb'))
def go(name, items):
    rows = [one_site(t.kwh.values, t.ghi.values, cap, 7 + i) for i, (cap, t) in enumerate(items) if len(t) >= 60]
    if '--quiet' not in sys.argv: report(name, rows)
    return rows
B = [(p[3], p[4], p[0]) for p in br if p[0] != 'PS_014']          # PS_014: broken sun sensor (13.8 kWh/m2/day)
H = [(h[3], h[4], h[0]) for h in hk]
yr = lambda t, y: t[[d.startswith(y) for d in t.index]]
go('BRAZIL complete days, on-site sun', [(c, t[(t['cov'] > .95) & (t.gcov > .95)]) for c, t, _ in B])
go('BRAZIL every day incl. outages', [(c, t[(t.kwh > 0) & (t.gcov > .95)]) for c, t, _ in B])
go('HONG KONG complete days, NASA sun', [(c, t[t['cov'] > .9]) for c, t, _ in H])
for y in ('2021', '2022', '2023'): go(f'HONG KONG {y}', [(c, yr(t[t['cov'] > .9], y)) for c, t, _ in H])
print('--- where do the flags fall in Hong Kong?')
from collections import Counter
a, b = Counter(), Counter()
for c, t, n in H:
    t = t[t['cov'] > .9]; v, g = t.kwh.values, t.ghi.values
    for i in np.where(theirs(v) > 3)[0]: a[t.index[i]] += 1
    for i in np.where(sun(v, g, c) > K)[0]: b[t.index[i]] += 1
print('theirs: dates', len(a), a.most_common(6)); print('sun:    dates', len(b), b.most_common(6))
