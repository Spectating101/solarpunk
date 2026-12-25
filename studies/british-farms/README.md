# Which British wind farms could it work at?

Start with `RESULT.md`. `PLAN.md` holds the predictions, written before any result.

To rerun: `fetch.py` reads two years of daily settlement data from Elexon's public API (about 10 minutes), `prep.py` packs it, `where.py` works out each farm, `stress.py`, `marginal.py` and `five.mjs` try to break the answer, `near.py` finds who is nearby, and `pack.py` and `list.mjs` write the files the page uses. They expect the half-hourly unit files made by `../scottish-wind/fetch.py` in `../wind/raw/`, and `repd_wind.json`: the operating wind farms of 20 MW or more from the government's Renewable Energy Planning Database, Q3 2026. Paths follow our working folders, so expect to adjust them.
