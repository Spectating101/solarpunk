# Switched-off wind in Britain, December 2025 to November 2026

How many hours a year could a machine beside a wind farm run on power the grid switched off? Predictions are in `PLAN.md`, results in `RESULT.md`.

`fetch.py` reads each unit's forecast, instructions and meter readings from Elexon's open API, `analyse.py` counts the hours, and `pack.py` writes the small file the simulator uses. `units.json` is Elexon's own list of units. Python 3 with numpy.

Contains BMRS data © Elexon Limited copyright and database right 2026.
