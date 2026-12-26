# Result: it can tell new use from moved use, with a few hundred homes

Run on 26 December 2026. The versions, tests and limits are in `PLAN.md`, each written before the step it covers.

| Limit for half B (groups of 250 and 500, up to 1,000 or so comparison homes) | Result | |
|---|---|---|
| Half moved, +10%: typical error at most 12 points | 11.4 with 250 homes, 8 with 500 | held, narrowly |
| Half moved, +20%: at most 7 points | 5 to 7 with 250 homes, 4 with 500 | held |
| Truth inside the 95% range in at least 88% of runs | 92% of 480 | held |
| Opposite verdicts: at most 2% | none | held |
| Nothing offered: no split given in at least 95% | 79 of 80 | held |

The runs at +10% and +20% used the same groups of homes, so the 480 are not all independent.

**The real homes.** 793 priced homes against 3,039 flat ones, all cheap hours: use rose 5.5% (4.6 to 6.4), and 36% of that was moved from ordinary hours within a day (12 to 64%). **We predicted more than half, so the best estimate went against us**, though the range does not rule it out.

## Checks chosen after seeing that
- **Dear hours.** Priced homes also used 5.3% less in high-price hours. That is as much energy as 56% of the extra. This method leaves those hours out, so the real homes' total use rose far less than "64% new" would suggest. We cannot say how much of it went to cheap hours.
- **Cheap hours with no dear hour within a day** (240 hours), the nearest thing here to a free-power offer: use rose 9.6% (8.3 to 11.0), and 13% was moved (0 to 39).
- **The two halves of the homes disagree**: 63% (20 to 100) and 14% (0 to 45). About 400 homes were not enough for a response this small.
- **Flat homes posing as priced**: no clear extra in 3 of 3.
- **Smaller schemes, on half A**: with 250 homes on each side and four months, or 100 homes and four months, the truth was in the range about 90 to 97% of the time. With 100 homes the range is often too wide to use.

## What it cannot do
- See use moved from two or three days away. When half was moved from the 72 hours either side it said about 17%. A 72-hour window was tried and was worse.
- Work without days free of offers.
- See a change that lasts all year, or a comparison group that was never alike. The priced homes volunteered.

## The page
`extra/moved.js` is the page's version. On 250 real priced homes against 300 flat ones it gives the study's sums to 15 digits. The page's try-it homes are made up, with a day-to-day wobble of 2.49% against 2.5% for real groups of 250. Over 40 sets of them the average error was under 4 points and the truth was in the range in 37 to 39 of 40.
