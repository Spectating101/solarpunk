# pvspike

Find daily solar readings that the day's sunshine cannot explain.

A common check flags any day above three times the average of the last five. In a wet climate that mostly catches sunny days after rain. `pvspike` divides each day by its own sunshine first.

```python
from pvspike import day_spikes, nasa_sunshine
sun = nasa_sunshine(22.336, 114.263, "2022-01-01", "2022-12-31")
result = day_spikes(kwh, sun, capacity_kw=54)      # kwh: a pandas Series indexed by date
result[result.flag]
```

Or: `pvspike readings.csv --capacity 54 --lat 22.336 --lon 114.263`

| Doubled days caught | Common check | strict | sensitive |
|---|---|---|---|
| Hong Kong, 60 rooftops | 16.4% | 10.7% | **59.5%** |
| Brazil, 45 plants, complete days | 5.1% | 0.7% | **94.2%** |
| Sydney, 300 homes, 2012-13 | 8.7% | 5.6% | **78.3%** |

| False flags per 1,000 days | Common check | strict | sensitive |
|---|---|---|---|
| Hong Kong | 24.1 | 1.8 | 1.5 |
| Brazil | 0.0 | 0.1 | 1.2 |
| Sydney 2012-13 | 0.7 | 0.6 | 2.3 |

It finds sudden jumps only. A site that is invented, or inflated evenly from the start, passes. A flag means look at the source, not that anyone cheated.

Full tests and limits: [the study](https://github.com/Spectating101/solarpunk/tree/main/studies/day-spike). For wider solar data cleaning, see [pvanalytics](https://github.com/pvlib/pvanalytics). MIT licence.
