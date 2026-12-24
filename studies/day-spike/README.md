# Day-spike check: allow for the weather first

**Result.** A common screen flags any daily reading above three times the average of the previous five. In a wet climate that mostly catches sunny days after rain. Dividing each day by its own sunshine first removes most of those false flags and catches more of the large spikes.

| Real sites, daily readings | Sites with a false flag: rolling rule | Sunshine-adjusted | Flags per 1,000 days: rolling | Adjusted |
|---|---|---|---|---|
| Hong Kong, 60 rooftops, 2021-23 | 100% | 25.0% | 24.12 | 1.82 |
| Brazil, 45 plants, complete days | 0% | 2.2% | 0.00 | 0.13 |
| Brazil, 50 plants, outage days kept | 8.0% | 2.0% | 0.81 | 0.30 |
| Sydney, 300 homes, 2011-12 | 93.3% | 6.3% | | |
| Sydney, 299 homes, 2012-13 | 8.4% | 6.4% | | |

In Hong Kong, 75.8% of the rolling rule's 1,140 flags fall on a day after five much duller days (average sunshine under 60% of that day's). Only 5.4% of unflagged days fit that pattern.

One real day multiplied, share caught (rolling / adjusted):

| | x2 | x3 | x5 | x10 |
|---|---|---|---|---|
| Hong Kong | 16.5 / 10.1 | 52.0 / 72.9 | 80.9 / 88.5 | 91.8 / 96.4 |
| Brazil, complete days | 4.5 / 0.5 | 53.7 / 96.4 | 92.0 / 98.6 | 98.8 / 98.8 |

The limit (2.52) is the 95th percentile of each site's largest ratio across 300 Sydney homes in 2010-11. It was fixed before the Brazil and Hong Kong files were opened and was not changed.

## A more sensitive setting (24 December 2026)
The rule above misses most doubled days. A second setting adapts to how steady each site is: it flags a day whose log ratio exceeds the larger of 2.5 times the site's usual spread and 0.5, and skips days under 2 kWh/m2. Those values were chosen on Sydney 2010-11 only. All eligible days were doubled in turn, so the first setting's figures differ slightly from the sampled ones above.

| | Doubled days caught: first setting | Sensitive | False flags per 1,000: first | Sensitive |
|---|---|---|---|---|
| Sydney 2011-12 | 7.0% | 73.6% | 0.95 | 2.13 |
| Sydney 2012-13 | 5.6% | 78.3% | 0.61 | 2.26 |
| Hong Kong | 10.7% | 59.5% | 1.82 | 1.48 |
| Brazil, complete days | 0.7% | 94.2% | 0.13 | 1.15 |

**It missed its own pass mark.** The marks were written down first (`sensitive/PROTOCOL.md`, local timestamp only). Hong Kong passed. Brazil caught far more than required, but with 1.15 false flags per 1,000 days against a limit of 1.0. It also catches slightly fewer very large spikes, because it ignores dull days: 86% against 97% at x10 in Hong Kong. Over a Sydney year it flags about 4 homes in 10 at least once, against 1 in 10. Use it when a person will look at the flags. Hong Kong and Brazil had already been used to describe the first setting, so a fresh set is still needed.

Two other ideas failed the same protocol and are not used. Comparing a site with its own previous year caught 1.6% of 10% inflation at the frozen limit, because honest homes recovering from faults jump further than that. Fitting two neighbours to find blended files caught none, because some honest homes look just as much like blends.

## Try it
In Python: `python/` in this repository (`pvspike`), with both settings.

In the browser: https://spectating101.github.io/solarpunk/spikes/ (your readings stay on your computer; the location and dates go to NASA to look up the sunshine).

## Limits
- It finds sudden jumps. A site inflated evenly, or invented outright, passes.
- Doubling one day is usually missed by both rules.
- In a dry, steady climate the rolling rule is already fine (Brazil, complete days).
- Hong Kong is one campus, so its 60 rooftops share the same weather: treat it as one climate, not 60 independent tests. It uses public NASA POWER sunshine.
- Brazil publishes only each plant's state, so on-site sun sensors were used. Public satellite sunshine would do somewhat worse. PS_014 was left out: its sensor reads an impossible 13.8 kWh/m2 a day.
- "False flag" assumes the published readings are honest. Real faults in the data would be counted as false.
- Not tested: Indonesia, Africa, or systems with batteries.

## Data and rerun
- Hong Kong: HKUST rooftop PV 2021-23, CC0, doi 10.5061/dryad.m37pvmd99 (copy: Zenodo 10909062).
- Brazil: de Jesus, Ferreira and de Aguiar, BR-PVGen v1.1, CC BY 4.0, doi 10.5281/zenodo.23739670.
- Sunshine: NASA POWER daily `ALLSKY_SFC_SW_DWN` at 22.336 N, 114.263 E, saved as `power_hk.json`.

`python3 scripts/brazil.py <dir>`, `python3 scripts/hongkong.py <dir>`, then `python3 scripts/tropics.py <brazil dir> <hong kong dir>`. Raw data is not stored here. The Sydney rows come from the Ausgrid homes used in [claim_readiness_benchmark_v2](https://github.com/Spectating101/policy-lab/tree/main/docs/research/claim_readiness_benchmark_v2).
