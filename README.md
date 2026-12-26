# SolarPunk

**Live page: https://spectating101.github.io/solarpunk/**

Wind and solar farms are often switched off, or paid nothing, because nobody can use the power at that moment. This project asks what happens if you spend it on the spot instead of storing it, and how anyone could prove that you did.

- **Simulator** (front page): pick one of 54 real British wind farms, or a German solar farm. Put a boiler, a Bitcoin miner, AI chips or a hydrogen plant beside it, run it on a year of power that had no buyer, and pay the farm what the grid pays it. A chart shows at which farms it still makes money. One switch asks whether the farm keeps its normal sale of the power, because if it does not, heat pays at none of them. British farms are in pounds and the German one in euros.
- **The result:** heat pays at 8 of the 54 farms even after the farm is paid in full. Five of those also pass when any one price is made worse, though not when several are. What decides it is mostly the farm's subsidy. Hydrogen shows more money than heat at four farms, but that leaves out compressing, storing and moving it. Every farm is in [`farms/british-farms.csv`](farms/british-farms.csv).
- **What the coin is for** (`coin/`): at another 32 farms heat falls short, but would pay if the grid passed on, as a price per coin, what it now spends on switching them off. Nobody has agreed to that. This page lets you try a price.
- **The coin rule:** a test coin is created only for power that was spare, was used in the same hour, and came on top of what that meter usually uses, added up over a whole month. People's use is also compared with homes that got no offer, and the smaller answer counts. The code is `measure/measure.js`, the same file the engine runs.
- **Measure** (`measure/`): give it meter readings, the hours when power was spare, and homes that got no offer. It works out how much extra was used, tests that against chance, and says how many test coins it would make. Nothing is uploaded.
- **Extra use** (`extra/`): the same measurement for anyone running a free or cheap power scheme, without the coins. It also works out how much of the extra was new and how much was only moved from nearby hours.
- **Fake a home** (`fake.html`, linked from Measure): tamper with solar readings and see which checks notice.
- **Research** (`research/`): ten studies, each with the predictions that turned out wrong.
- **Check a file** (`check/`, linked from Measure): screen your own solar CSV in the browser. Nothing is uploaded.
- **Other tools:** sudden jumps (`spikes/`, and the small Python tool in `python/`) and the hourly solar simulator (`lab/`).

The checking engine is in [policy-lab](https://github.com/Spectating101/policy-lab). It holds the full coin rule (`surplus-spend`) and a command-line version of the Measure page.

The first public run of the rule is [on the Sepolia test network](https://sepolia.etherscan.io/tx/0xffcd7ea74efb0226a5ef3dd5b9a9fee5be9e09a0d3b024f68163e9d4ed2d4f22): 567,581 test coins for November 2026. The spare power was real, the boiler that used it was a model, and this project signed for both records itself.

The coin exists only in tests. It has no monetary value and is not for sale. The outside meter records shown here are simulated, and no utility has signed anything for this project. Nothing has been peer reviewed. This is not financial advice.

## Run it

Static files, no build step: `python3 -m http.server` in this folder.

## Studies in this repository

- `studies/british-farms/`: at which British wind farms does using switched-off power pay? Predictions, method, result and stress tests.
- `studies/moved/`: was the extra use new, or moved from other hours? Tested on London homes.
- `studies/usual-use/`: does the coin rule pay people who did nothing? Compared with OpenDSM on real homes.
- `studies/london/`: the rule on 914 London homes that really were offered cheap hours. The first version counted too much, so it was changed and tested again on homes kept back.
- `studies/chance/`: how often the Measure page is fooled by chance.
- `studies/scottish-wind/`: how many hours a machine could run on switched-off British wind.
- `studies/day-spike/`: why a sunny day after rain looks like fraud.

## Data

- British wind: contains BMRS data © Elexon Limited copyright and database right 2026.
- British farm details: Renewable Energy Planning Database, Q3 2026. Contains public sector information licensed under the Open Government Licence v3.0.
- British price contracts: Low Carbon Contracts Company, Open Government Licence v3.0.
- German prices and solar: Bundesnetzagentur, SMARD.de, CC BY 4.0, through energy-charts.info.
- Homes: Ausgrid solar home electricity data, CC BY 3.0 AU, with home numbers removed.
- Hong Kong rooftops: HKUST, CC0, doi 10.5061/dryad.m37pvmd99.
- Brazilian plants: BR-PVGen v1.1, CC BY 4.0, doi 10.5281/zenodo.23739670 (results only).
- Sunshine: NASA POWER. Sydney temperature: Open-Meteo, CC BY 4.0 (used in a study, not included).

Code is under the MIT licence. The Archivo font is under the SIL Open Font License (`fonts/OFL.txt`). To cite, see `CITATION.cff`.
