"""Find daily solar readings that the day's sunshine cannot explain."""
import argparse, json, sys, urllib.request
import numpy as np
import pandas as pd

__version__ = "0.1.0"
WINDOW, NEEDED = 30, 15


def day_spikes(kwh, sunshine, capacity_kw, mode="strict"):
    """Score each day against the site's own recent output per unit of sunshine.

    kwh, sunshine: Series indexed by date (kWh, and kWh/m2 of sunshine). Missing calendar days count as gaps.
    mode: "strict" flags a day above 2.52 times the usual. "sensitive" also adapts to how steady the site is and
    catches most doubled days, at the cost of more flags in some climates; it ignores days under 2 kWh/m2.
    Returns a DataFrame: kwh, sunshine, ratio (times the usual) and flag. A day it could not judge has ratio NaN.
    """
    if mode not in ("strict", "sensitive"):
        raise ValueError("mode must be 'strict' or 'sensitive'")
    if not capacity_kw > 0:
        raise ValueError("capacity_kw must be above zero")
    kwh = pd.Series(kwh, dtype=float)
    kwh.index = pd.to_datetime(kwh.index)
    if kwh.index.has_duplicates:
        raise ValueError("each date may appear once")
    if np.isinf(kwh).any():
        raise ValueError("kwh must be finite")
    sun = pd.Series(sunshine, dtype=float)
    sun.index = pd.to_datetime(sun.index)
    d = pd.DataFrame({"kwh": kwh}).sort_index().asfreq("D")
    d["sunshine"] = sun.reindex(d.index)
    r = (d.kwh / d.sunshine).where(d.sunshine > 0)
    before = r.shift(1).rolling(WINDOW, min_periods=NEEDED)
    usual = before.median()
    judged = (usual > 0.1 * capacity_kw) & (np.arange(len(d)) >= WINDOW)
    d["ratio"] = (r / usual).where(judged)
    if mode == "strict":
        d["flag"] = d.ratio > 2.52
    else:
        log = np.log(r.where(r > 0))
        spread = 1.4826 * log.shift(1).rolling(WINDOW, min_periods=1).apply(
            lambda w: np.nanmedian(np.abs(w - np.nanmedian(w))), raw=True)
        limit = np.exp(np.maximum(2.5 * spread, 0.5))
        d["flag"] = (d.ratio > limit) & (d.sunshine >= 2)
    return d


def nasa_sunshine(lat, lon, start, end):
    """Daily sunshine (kWh/m2) from NASA POWER, free and without a key. Sends the location and dates to NASA."""
    if not (abs(lat) <= 90 and abs(lon) <= 180):
        raise ValueError("lat must be within 90 and lon within 180")
    f = lambda t: pd.Timestamp(t).strftime("%Y%m%d")
    url = ("https://power.larc.nasa.gov/api/temporal/daily/point?parameters=ALLSKY_SFC_SW_DWN&community=RE"
           f"&latitude={lat}&longitude={lon}&start={f(start)}&end={f(end)}&format=JSON")
    with urllib.request.urlopen(url, timeout=60) as reply:
        s = pd.Series(json.load(reply)["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"], dtype=float)
    s.index = pd.to_datetime(s.index, format="%Y%m%d")
    return s.where(s >= 0)


def main(argv=None):
    a = argparse.ArgumentParser(prog="pvspike", description=__doc__)
    a.add_argument("csv", help="two columns with a header: date,kWh")
    for n in ("capacity", "lat", "lon"):
        a.add_argument("--" + n, type=float, required=True)
    a.add_argument("--mode", choices=("strict", "sensitive"), default="strict")
    o = a.parse_args(argv)
    kwh = pd.read_csv(o.csv, index_col=0, parse_dates=True).iloc[:, 0]
    d = day_spikes(kwh, nasa_sunshine(o.lat, o.lon, kwh.index.min(), kwh.index.max()), o.capacity, o.mode)
    hits, judged = d[d.flag], int(d.ratio.notna().sum())
    for day, row in hits.iterrows():
        print(f"{day.date()}  {row.kwh:g} kWh  {row.ratio:.1f} times the usual for its sunshine")
    print(f"{len(hits)} flagged of {judged} days judged" if judged else "Too little data to judge any day")
    return 2 if len(hits) or not judged else 0


if __name__ == "__main__":
    sys.exit(main())
