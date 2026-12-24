# Three detector upgrades: rules and pass marks, fixed before any scoring (24 Dec 2026)
Ideas proposed by Gemini Neon. Sydney = Ausgrid 300 homes. Tune only on the calibration year named; score every other set once.

1. SPIKE. Flag day i if log(r_i/m) > max(z*S, f) and g_i >= gmin, r = kWh per unit sunshine, m = median and
   S = 1.4826*MAD of log r over the previous 30 days (at least 15 usable). z, f, gmin chosen on Sydney 2010-11 to maximise the share
   of doubled days caught with false flags <= 2.0 per 1,000 days there.
   Pass (all): Brazil complete days x2 caught >= 60% at <= 1.0 false flags per 1,000 days; Hong Kong x2 caught >= 35% at <= 2.5.
   Hong Kong and Brazil were already used to describe the old rule, so they are not fresh to us, but no value here is tuned on them.
2. OWN HISTORY. q = site's month kWh/kW over the median of its weather cell (>= 10 homes, else all homes). L = log(q_t / q_same month
   last year). Threshold = 99th percentile of honest L, 2011-12 against 2010-11. Score 2012-13 against 2011-12 with x1.10 and x1.25
   planted from the start of the year. One month, and the mean of three months in a row (own threshold, same method).
   Pass: x1.10 caught >= 50% in one month or >= 80% over three, with <= 3% of honest cases flagged.
3. BLEND. Best non-negative two-neighbour fit (15 most similar homes of the cell) to a site's half-hourly month. Statistic = share of
   variance left over. Threshold = 0.5th percentile of honest 2010-11 site-months. Fakes: mean of two real homes' per-kW readings, noise 3% and 10%.
   Score 2011-13. Pass: 3% blends missed <= 25% with <= 1% of honest cases flagged.
A failed mark is reported as failed.
