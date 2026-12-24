import numpy as np, pandas as pd, pytest
from pvspike import day_spikes

def site(n=60):
    i = pd.date_range("2024-01-01", periods=n); sun = pd.Series(3 + 2 * np.sin(np.arange(n)), i)
    return sun * 40 * (1 + .05 * np.cos(np.arange(n) * 1.7)), sun

def test_honest_site_passes():
    k, s = site(); assert not day_spikes(k, s, 50).flag.any() and not day_spikes(k, s, 50, "sensitive").flag.any()

@pytest.mark.parametrize("mode,times,hit", [("strict", 2, False), ("strict", 3, True), ("sensitive", 2, True)])
def test_one_changed_day(mode, times, hit):
    k, s = site(); day = s.index[(s > 3) & (np.arange(60) > 40)][0]; k[day] *= times
    f = day_spikes(k, s, 50, mode); assert f.flag[day] == hit and f.flag.sum() == int(hit)

def test_missing_days_are_gaps():
    k, s = site(); d = day_spikes(k.drop(k.index[20:25]), s, 50); assert len(d) == 60 and d.kwh.isna().sum() == 5

def test_bad_input():
    k, s = site()
    for bad in (lambda: day_spikes(k * np.inf, s, 50), lambda: day_spikes(k, s, 0), lambda: day_spikes(k, s, 50, "x"), lambda: day_spikes(pd.concat([k, k]), s, 50)):
        with pytest.raises(ValueError): bad()
