# Where in Britain does it work? (written 25 Dec 2026, before any result below was computed)
**Why:** the page shows two British farms picked by us. A sceptic asks "did you pick a good one, and a good year?" Answer with every affected farm and two years.
**Known already:** hours per unit for Dec 2025 to Nov 2026 (wind/RESULT.md); payments by first bid price for four units only (Viking 13.4, Seagreen 10.8, Moray East 1.7, Lochluichart 90.0 pounds).
**Data:** Elexon indicative settlement, every day 1 Dec 2024 to 30 Nov 2026: bid cash per unit per half-hour (what the farm was really paid), and accepted bid volumes.
**Farm:** units of one wind farm added together; at least 50 MW in total and at least 1 GWh switched off in the later year. Unnamed supplier groups left out and counted. Offshore shown apart: a boiler cannot sit there.
**Same model as the page:** 10 MW share of the farm, 3 MW boiler, 45 euro per MWh of heat, 150 euro per kW, 7%, 20 years, 2% upkeep. No tuning per farm.
**Two tests per farm:** (A) pays with free power; (B) still pays after making up the farm's whole payment per MWh.
**Predictions**
1. A passes at 60 to 75% of affected onshore farms.
2. B passes at under 25% of them; mostly newer farms without old subsidies.
3. Median payment across onshore farms, weighted by farm: 50 to 90 pounds per MWh.
4. My bid-price figures for the four units agree with settlement cash within 10%.
5. Year on year: farms passing B in the earlier year still pass in the later year at least 70% of the time.
**Would weaken the thesis:** fewer than 5 onshore farms pass B, or fewer than half of the earlier year's passes repeat. Report either way.

## Added 25 Dec 2026, still before any payment result was computed
**Third test (C):** Ofgem's guidance for generators (May 2025, 1.5 to 1.10) says farms on the old subsidy may claim certificates for power used on site by the operator, or sold to a neighbour by private wire. So a farm on that scheme that runs a machine gives up its switch-off payment but can still claim its certificate. C = pays after making up the payment minus the certificate.
**Certificate:** 0.9 per MWh at the 2026-27 price of 69.34 pounds = 62.41 pounds. Farms opened before April 2013 get 1.0, so 0.9 is the low side. The machine gets only the certificate years left (20 years from opening, none after March 2037) to pay for itself.
**Who is on it:** the government list (REPD, Q3 2026) leaves the rate blank, so this is inferred: opened by 31 March 2019 and no newer contract (CfD). Checked against what they were paid.
**Volumes:** 'Tagged' accepted volume, the version another project found matches (ConnorLava42/scottish-wind-curtailment). Check against our own switched-off energy.
**Prediction 6:** C passes at more farms than B, but still under half of old-subsidy farms. Lochluichart fails narrowly (90 - 62 = 28 pounds, 33 euro, against a break-even of 24).
**Prediction 7:** inferred old-subsidy farms were paid at least 40 pounds per MWh more than the others.
