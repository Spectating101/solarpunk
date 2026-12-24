# Our "usual use" against OpenDSM's (24 Dec 2026, written before running)
OpenDSM 1.2.7, Apache-2.0, LF Energy. Its demand-response model (CalTRACK hourly, one segment).
200 of the 299 Ausgrid homes, picked at random (seed 20261224): 100 claim, 100 are only a comparison group. July 2012 to June 2013, first half of 2012 as lead-in.
Spare hours: the three page sites laid over by date. Every method is judged on the same hours: those where our rule has ten days to go on. Extra is netted by calendar month, never below zero.

- **B** ours, 3.0.0: last ten days without spare power at that hour.
- **E** OpenDSM on the home's own meter: fitted on the 60 days before each month, spare hours left out, Sydney temperature.
- **F** E, corrected by the 8 comparison homes with the most similar daily shape.
- **H** E, corrected by all 100 comparison homes.
- **G** ours, corrected by all 100 comparison homes.
Correction = usual x (what the comparison homes used / what the method expected them to use), hour by hour. This is OpenDSM's percent difference-in-differences weighted by model size.

Measured: false coins (% of ordinary use in those hours, nobody responds); credit (coins as % of true extra, 31% planted response); typical monthly error for one home (median of |net| / ordinary use).
**Pass:** false under 5% and credit at least 80% at all three sites, as before.
**Switch rule:** adopt another method only if it passes and has at least a quarter fewer false coins than ours at all three. If only the corrected ones win, keep ours for a lone meter and offer the corrected one where a supplier can give a comparison group.
**Predictions:** E about the same as ours (within 1 point). F and H clearly better than E. H best. G close to H.
**Fairness check:** 20 homes at Viking refitted weekly instead of monthly, to see whether monthly fits hold OpenDSM back.

## Amendment, after the first results
OpenDSM gave absurd values in 0.02 to 1.1% of judged hours. Most at the solar site came from hours of the week with no training data, because we leave out the spare hours. That is a poor way to use it, so it gets a second chance with help ours does not get:
1. predictions limited to between zero and the most that home used in an hour in its previous 60 days;
2. hours whose hour of the week had no data dropped for every method;
3. also fitted on 180 days instead of 60.
The switch rule is unchanged. Both the raw and the repaired results are reported.
4. Weekly refits closed much of the gap at Viking, so the 20-home weekly check also runs at the other two sites.
5. Exploratory, not planned: the same methods when 50 homes claim as one (200 random groups), with and without the comparison group.
