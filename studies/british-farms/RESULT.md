# Where in Britain does it work? Result, 25 Dec 2026
Method and predictions: PLAN.md, written before any result (hashes and times in plan.time). Figures below come from the page's own model; where.py is a second version in Python and agrees within 0.001%.

**54 onshore farms** of 50 MW or more with at least 1 GWh switched off, 1 Dec 2025 to 30 Nov 2026: 3,802 GWh. Two unnamed supplier groups and 11 offshore farms are left out.
3 MW boiler beside a 10 MW share, heat at 45 euro per MWh, boiler 150 euro per kW:
| Test | Farms where heat pays |
|---|---|
| A. Power is free | 40 of 54 |
| B. Farm paid in full what the grid paid it | **8**: Viking, Gordonbush Extension, Dorenell, Beinn an Tuirc 3, Benbrack, Cumberhead, North Kyle, Hagshaw Hill |
| C. Old farms also keep their certificate | 4 more: Strathy North, Bhlaraidh, Stronelairg, Corriegarth (thin: 4,000 to 16,000 euro a year) |

The eight hold 48% of the switched-off energy at the 54.
**What decides it:** 35 farms inferred to be on the old subsidy were paid 77 to 98 pounds per MWh (median 86). The other 19: -8 to 78 (median 29).
**Stress:** boiler at twice the price: 5 of the 8 still pass. Heat at 30 euro: 5. Both: 4 (Viking, Gordonbush Extension, Dorenell, Beinn an Tuirc 3).
**One at a time, each leaves the same five** (Viking, Gordonbush Extension, Dorenell, Beinn an Tuirc 3, Benbrack): boiler at twice the price, heat at 30 euro, farm wants 20 pounds more, everything paid back in five years (five.mjs). Only in the heating season, October to April: 6 of 8 (marginal.py).
**The assumption that matters most:** the farm still gets its switch-off order and keeps its normal sale of the power, so the machine only replaces the payment. The 2022 ClimateXchange study uses the same bar and calls the metering rules unsettled. If the normal sale were lost too, 0 of 54 would pass. Found by an outside review by another AI model (Gemini), after the first result.
**Year before** (Dec 2024 to Nov 2025, switched-off power only): 3 farms passed B (Viking, Gordonbush Extension, Beinn an Tuirc 3) and all 3 passed again. Of 35 that passed A, 29 did. Dorenell failed the year before: it was paid 42 pounds then and 11 now.
**Check against others:** all British wind, calendar 2025: 382 million pounds and 10,241 GWh by our count. Another project counts 361.8 million and 10,068 GWh for Scotland alone (ConnorLava42/scottish-wind-curtailment).

**Predictions:** 1 held (74%). 2 held (15%). 3 held (80). 4 partly: Viking, Seagreen and Lochluichart within 10%, Moray East was not (2.0 against 1.7). 5 held, on three farms only. **6 failed:** counting certificates adds fewer farms than expected, 4 against the 8 that pass without them, and Lochluichart misses by a lot, not narrowly. 7 held (57 pounds).

**Nearby** (near.py, OpenStreetMap): Dorenell has two Speyside distilleries about 7 km away, Gordonbush Extension two at 9 km. North Kyle and Beinn an Tuirc 3 are not in the government list, so their distances start from the farm next door. Nobody has been asked.

**Not covered:** whether anyone near a farm wants the heat, cables, land, permits, the farm's own view. Settlement figures are the early ones and can change. The subsidy type is inferred from the opening date and contracts. Whether a farm behind its own meter really gives up the payment is not settled (ClimateXchange, 2022).
