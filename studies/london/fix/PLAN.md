# Making the coin rule pay about the right amount

Written on 25 December 2026, before any of the versions below was run. The first London test (the folder above) had already been seen: the rule said 7.2% where the comparison with the year before said 2.9%.

**Homes.** London homes with at most 48 missing half-hours from 1 September 2012 to 31 December 2013, gaps filled with the home's own average for that half-hour of the week. Each home goes to half A or half B by the last bit of the SHA-256 of its id. Versions are compared on A only. B is opened once, after the choice and the limits for it are written down here.

**Versions**
- `own`: the rule today. Usual is the home's own ten recent days.
- `own+group`: that, corrected by how far a comparison group strayed from its own ten recent days.
- `before`: usual is what the comparison group used in the same hour, times the ratio between the two groups before any offer, for that hour of the day, weekdays and weekends apart.
- `before, one ratio`: the same with one ratio for all hours.
- `before, matched`: `before`, with comparison homes picked to be like the claiming homes in size and evening share before the offers.
- `smaller`: the smaller of `own` and `before`, month by month.

Comparing with people who got no offer, from a period before the offers, is a standard method and not ours. OpenDSM includes several versions.

**Tests**, claims of 50 homes against 200 comparison homes:
1. *Nothing offered.* Flat-price homes play both parts. Every coin is a mistake.
2. *Known response.* The same, with 10% added in cheap hours and 3% taken off ordinary hours. The right answer is known exactly.
3. *Unusual claimants.* As 1, but the claimants are drawn from the quarter that uses most, and from the quarter with the highest evening share.
4. *Real response.* Priced homes, judged by flat-price homes that are in no comparison group. This uses the same idea as `before`, so it tests noise, not the idea itself. Tests 1 to 3 do not have that weakness.

**Choice.** The version with the smallest average error in coins, as a share of use in cheap hours, over tests 1, 2 and 3 on A. Within 0.3 points the simpler one wins, in the order listed.

---

# The choice, and the limits for half B

Added after half A and before opening half B.

**Chosen: `smaller`.** Average error on A over tests 1 to 3: 0.99 points, against 2.07 for today's rule and 1.71 for the next best. `before` alone was no better than today's rule (2.29): 50 homes drift too much from one year to the next.

**New chance test.** Redraw the claiming homes and the comparison homes 200 times. "Clear" if extra use, by the smaller measure, is above zero in at least 97.5% of them.

**Limits for B**, 50 homes against 200, unless stated:
1. Nothing offered: coins on less than 1.5% of use, and "clear" at most 3 times in 100. Unusual claimants: also less than 1.5%.
2. Known 10% response: average error at most 2.5 points and smaller than today's rule. "Clear" at least 55 times in 100.
3. Average error over tests 1 to 3: at most 1.4 points, and below today's rule.
4. All priced homes, judged by flat-price homes kept apart: the new measure within 2 points, and nearer than today's rule.

If any fails, the rule is not adopted as it stands and the result is published anyway.
