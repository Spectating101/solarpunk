# Where in Britain does it work? Result, 25 Dec 2026, extended 26 Dec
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
**Together they are not survivable:** with the farm wanting 20 pounds more and a five-year payback, 0 of 54 pass (together.mjs).
**The assumption that matters most:** the farm still gets its switch-off order and keeps its normal sale of the power, so the machine only replaces the payment. The 2022 ClimateXchange study uses the same bar and calls the metering rules unsettled. If the normal sale were lost too, 0 of 54 would pass. Found by an outside review by another AI model (Gemini), after the first result.
**Year before** (Dec 2024 to Nov 2025, switched-off power only): 3 farms passed B (Viking, Gordonbush Extension, Beinn an Tuirc 3) and all 3 passed again. Of 35 that passed A, 29 did. Dorenell failed the year before: it was paid 42 pounds then and 11 now.
**Check against others:** all British wind, calendar 2025: 382 million pounds and 10,241 GWh by our count. Another project counts 361.8 million and 10,068 GWh for Scotland alone (ConnorLava42/scottish-wind-curtailment).

**Predictions:** 1 held (74%). 2 held (15%). 3 held (80). 4 partly: Viking, Seagreen and Lochluichart within 10%, Moray East was not (2.0 against 1.7). 5 held, on three farms only. **6 failed:** counting certificates adds fewer farms than expected, 4 against the 8 that pass without them, and Lochluichart misses by a lot, not narrowly. 7 held (57 pounds).

## Added 26 December (not predicted in advance)
**What a coin would have to be worth** (coin.mjs, in euro cents; the page and the CSV show pence at 0.8367 pounds to the euro: 13 farms at 1p, 18 at 4p, 22 at 6p, 33 at 8p, middle farm 6.1p against 8.6p saved). One coin is 1.05 kWh of spare power used, after a ten-day start. With the farm paid in full by the machine, heat pays at 8 farms with coins worth nothing, 13 at 1 cent, 18 at 5, 27 at 8 and 33 at 10. At 32 farms the boiler falls short but the shortfall is smaller than what the grid now pays the farm, so passing that saving on would be enough. That is the same arithmetic as test A (40 = 8 + 32). At the middle one of the 32 a coin must earn 7.3 cents, and the grid pays about 10.3 cents for the same power. 14 farms lose money even with free power. It assumes the machine takes over the payment, and nobody has agreed to pay for coins.
**Official contracts** (contracts.py, Low Carbon Contracts Company data API). Eight of the 54 have one. Four are being paid under it: Dorenell, Kype Muir, Middle Muir, Benbrack. Four have not started: Viking (two contracts covering 443.6 MW, 2027 and 2028), North Kyle, Hagshaw Hill, Limekiln. Contract price minus daily market price against what the grid paid: Dorenell 40 against 42 pounds, then 7 against 13; day-by-day correlation 0.85 and 0.90. Kype Muir and Middle Muir were paid 24 to 29 pounds more than that. Benbrack -48 against -39, on 44 days. So a contracted farm gets dearer when power gets cheaper: Dorenell stops paying if power in those hours sells below about 88 pounds, and it averaged about 76 the year before, when it failed.
Prices for contracts that have not started are the 2012 auction prices raised by the same factor as Benbrack's (1.4865, which also gives the published AR6 price). They are estimates.
The 35 farms inferred to be on the old subsidy: none is on the contract list. Ofgem's own register refused automated reading, so that inference is still ours.
**Cable** (reach.py). Southern Electric Power Distribution's April 2026 charges put 11 kV cable in unmade ground at 147 to 197 pounds a metre. On a five-year payback a 3 MW boiler buys 3.3 to 4.5 km at Viking, 2.8 to 3.7 at Gordonbush Extension, 1.9 to 2.5 at Dorenell, 1.2 to 1.6 at Beinn an Tuirc 3 and 0.6 to 0.8 at Benbrack. A 7.5 MW boiler beside the whole farm buys 8.2 to 11.0 km at Gordonbush Extension (distilleries at 8.8 km) and 6.4 to 8.5 at Dorenell (6.5 km). Cable only, in a straight line, at a southern English price.
**A real 3 MW boiler beside a whole farm**, not a 10 MW share: 9 of 54 pay (Limekiln joins), and the same five on a five-year payback.

**Nearby** (near.py, OpenStreetMap): Dorenell has two Speyside distilleries about 7 km away, Gordonbush Extension two at 9 km. North Kyle and Beinn an Tuirc 3 are not in the government list, so their distances start from the farm next door. Nobody has been asked.

**Not covered:** whether anyone near a farm wants the heat, cables, land, permits, the farm's own view. Settlement figures are the early ones and can change. The old subsidy is inferred from the opening date. Whether a farm behind its own meter really gives up the payment is not settled (ClimateXchange, 2022).
