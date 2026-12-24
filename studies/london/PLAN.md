# Does the coin rule see a real response? The London trial

Written on 25 December 2026, after reading the price schedule and before reading any home.

**Data.** Low Carbon London, UK Power Networks, CC BY 4.0. About 1,100 homes had a price that changed through 2013: Low (3.99p), Normal (11.76p) and High (67.20p) per kWh. About 4,500 had a flat price (14.228p). Low covers 1,660 of 17,520 half-hours and High 788. Low-price half-hours stand in for spare hours. The signals imitated the running of a grid with a lot of renewables. They were not real surplus.

**The real response** is worked out without our rule, from the flat-price homes. For each half-hour of the day (weekday and weekend apart), the ratio of priced to flat homes is taken before the trial, in the second half of 2012. The response is use in Low half-hours minus flat-price use times that ratio, as a share of the latter. A second version takes the ratio from Normal half-hours in 2013.

**Our rule** is `measure/measure.js`, unchanged, with a `spare` flag on Low half-hours.

**Homes.** Only homes with every reading from 1 November 2012 to 31 December 2013, as the tool demands. If fewer than 300 priced homes qualify, gaps of up to 48 half-hours a home are filled with that home's own average for the half-hour of the week, and this is said.

**Predictions**
1. All flat-price homes together: the rule pays for less than 2% of use, and does not say "clear".
2. All priced homes together: "clear", with extra use of 5 to 20%.
3. Our figure for the priced homes is within 3 percentage points of the real response.
4. Groups of 50: at least 80% of priced groups come out "clear", and at most 5% of flat-price groups.
5. Single homes: at most 10% of flat-price homes come out "clear".

**If 1, 3 or 4 fails, the page says so**, and the rule changes or its claim is cut down. High-price hours should lower "usual" and make our figure too big. I will show the result with those hours left out of "usual" as well, but the first run is the rule as it stands.
