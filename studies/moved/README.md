# Was it new, or just moved?

When a scheme makes people use more in spare hours, some of it is taken from other hours. This tests a way to tell the two apart on real London homes. Limits in `PLAN.md`, answers in `RESULT.md`.

Data: Low Carbon London, UK Power Networks, CC BY 4.0, from the [London Datastore](https://data.london.gov.uk/dataset/smartmeter-energy-use-data-in-london-households). The readings are not copied here. Make `use.bin` and `homes.txt` as in `../london/README.md`, then:

```sh
python3 prep.py ../london/data Tariffs.xlsx shift.npz
python3 choose.py shift.npz 0 25 1               # half A: compare the versions
python3 ranges.py shift.npz 1 20 91250 24 250 .1 # half B: errors and ranges
python3 real.py shift.npz                        # the priced homes
python3 checks.py shift.npz days                 # also: halves, flat, dear
python3 parity.py shift.npz OUT && node parity.mjs ../../extra/moved.js OUT
```
