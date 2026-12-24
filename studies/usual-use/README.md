# Does the coin rule pay people who did nothing?

The rule credits only use above what a meter usually records. Homes go up and down by chance, so a careless version pays for nothing. We ran it on a year of real readings from Sydney homes that were offered nothing, where every coin is a mistake.

**1. Our first version failed** (`FIRST_PLAN.md`, `FIRST_RESULT.md`, `first_test.py`). Counting only the hours above usual paid coins on 21 to 23% of ordinary use. Adding up highs and lows over each calendar month cut that to 4.4 to 4.9%.

**2. Against OpenDSM** (`PLAN.md`, `OUTPUT.txt`). OpenDSM 1.2.7 (LF Energy, Apache-2.0) is the established open tool for measuring changes in energy use. 100 homes claim and 100 others are a comparison group. False coins as % of ordinary use, lower is better:

| Spare hours from | Ours | OpenDSM, monthly fits, repaired | Ours, 50 homes together | OpenDSM, 50 homes together |
|---|---|---|---|---|
| Viking wind | 4.2 | 7.6 | 1.6 | 3.0 |
| Lochluichart wind | 3.9 | 7.5 | 0.3 | 2.1 |
| German solar | 5.3 | 11.7 | 0.3 | 4.8 |

Credit for a planted 31% response: ours 91 to 95% alone and 84 to 92% in groups. OpenDSM 95 to 116% alone, because it also pays for noise.

- On 20 homes with weekly fits, OpenDSM improves to 5.4 to 7.8%, against 3.0 to 3.7% for ours. At Viking its typical monthly error then equals ours.
- Fitting on 180 days instead of 60 makes OpenDSM worse. Recent days matter most.
- A comparison group did not cut false coins for single homes. For groups of 50 using our rule it lifted credit to 97 to 101%, with 0.9 to 2.0% false.

**Wrong predictions:** we expected OpenDSM to match ours within a point, and the comparison group to help it clearly. Neither happened.

**Read this fairly.** Spare hours are left out of the fit, and there are many of them, which is hard on a model with a term for every hour of the week. Its raw output held some absurd values, so we limited it to what each home had really used and dropped hours it had no data for (planned after seeing the first results, see the amendment). OpenDSM does many jobs this rule cannot, such as adjusting for weather. The group test was not planned in advance. The result is for this job, on Sydney homes from 2012 and 2013, with a planted response. On the 589 solar hours left after that repair, ours is 5.3%, just above our own 5% limit. On all 658 it is 4.8%.

**Still open:** using less on ordinary days lowers "usual" and is not detected.

## Run it
Python 3.13 with `opendsm==1.2.7` and `multimethod<2`. Set `AUSGRID` to a folder with the Ausgrid "Solar home" files and `TEMPS` to one with `t2012.json` and `t2013.json` (Open-Meteo archive, hourly temperature_2m, latitude -33.87, longitude 151.21, UTC). Then `python fit.py monthly`, `python fit.py long`, `python fit.py weekly`, `python compare.py`, `python group.py`. The homes' readings are not included here.
