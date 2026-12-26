# Was it new, or just moved?

Written on 26 December 2026, after reading the 2013 price schedule and before running anything below on any home. The London homes themselves are not new to us: two earlier studies used them, and we already know that priced homes used about 3 to 5% more in cheap hours and 2.5 to 4% less in ordinary hours. We had not said whether that was moved use.

**Question.** When a scheme makes people use more in spare hours, how much of that was taken from nearby hours, and how much is use that would not have happened?

**Method.** Two sums, both against homes that got no offer:
- *Extra*: use in spare hours above usual.
- *Taken from nearby*: use below usual in the ordinary hours close to them.

Moved share = taken from nearby / extra, kept between 0 and 100%. The rest is new.
Usual for an hour is what the comparison homes used in that hour, times the ratio between the two groups in the same hour of the day on *quiet* days, days with no cheap or dear price. High-price hours are in neither sum. Comparing against a group that got no offer is a standard method and not ours.

**Versions**
- `year`: nearby means every ordinary hour of the year, and the ratio comes from before the trial (September to December 2012).
- `day`: nearby means the same calendar day. Ratio from quiet days within 28 days either side.
- `24h`: nearby means within 24 hours before or after a cheap run. Same ratio, but quiet days that hold such hours are left out.
- `24h, smooth`: the same, with one ratio for each hour of the day instead of weekdays and weekends apart.

**Range.** The homes are redrawn 200 times; the 95% range of the moved share is reported.

**Tests with a known answer.** Flat-price homes play both parts. Cheap hours get 10% or 20% more, all of it in a random third of the homes. Then 0, 50 or 100% of that is taken out of ordinary hours in the 24 hours either side, in proportion to use. Groups of 50, 100, 250 and 500, with up to four times as many comparison homes.
A harder case: half is taken evenly from the 72 hours either side, which a 24-hour window should partly miss.

**Choice.** Homes are split in halves by the last bit of the SHA-256 of their id, as before. Versions are compared on half A by typical (median) error in the moved share, at 250 homes. Within 2 points the simpler one wins, in the order listed. The limits for half B are written here before it is opened.

**Then the real homes.** All priced homes with at most 48 gaps, once, with the chosen version. Whatever comes out is reported, including "cannot tell".

**Known weakness.** Homes volunteered for the changing price, so priced and flat homes can differ. The quiet-day ratio removes a steady difference, not one that shows up only on cheap days. A change that lasts all year, such as a new habit of using less, is part of "usual" here and is not seen.

## Added after half A, version comparison (half B still closed)
`24h, smooth` has the smallest error at 250 homes on three separate draws (2 to 5 points; the next best 4 to 12). It is chosen. The harder case shows its limit: when half was taken from the 72 hours either side, it saw only about a third of that. So two things are still tried on half A: the same version with a 72-hour window, and whether the 95% range holds the true share about 95 times in 100.

## The choice, and the limits for half B (written before opening it)
A 72-hour window was much worse (errors of 25 to 62 points when something had moved): it leaves too few quiet days. Dropped. **Chosen: `24h, smooth`.** It claims only what moved within about a day of the spare hours. Use moved from further away counts as new, and the page must say so.

No split is given unless extra use is above zero in at least 97.5% of the redraws.

Limits, groups of 250 and 500 homes, 40 runs a case:
1. Half moved: typical error at most 12 points at +10% and at most 7 at +20%.
2. The truth is inside the 95% range in at least 88% of all runs with 0, 50 or 100% moved within 24 hours.
3. Opposite verdicts (range wholly above half when nothing moved, or wholly below half when all of it moved): at most 2% of runs.
4. Nothing offered: a split is refused in at least 95% of runs.
If any fails it is reported as failed, and the page does not get the feature as it stands.

**Real homes, prediction:** all 793 priced homes against all 3,039 flat ones: more than half of the extra was moved.
