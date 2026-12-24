# Does the coin rule see a real response?

The limits in `PLAN.md` were written before any home was read. `RESULT.md` has the answers, including the prediction that failed.

Download `LCL-FullData.zip` (765 MB) and `Tariffs.xlsx` from the [London Datastore](https://data.london.gov.uk/dataset/smartmeter-energy-use-data-in-london-households) (UK Power Networks, CC BY 4.0). The readings are not copied here. The zip uses Deflate64, so it needs 7-Zip. Then, from this folder:

```sh
mkdir -p data/out && gcc -O2 -o data/pack pack.c -lm
7z x -so LCL-FullData.zip | data/pack data
python3 test.py data Tariffs.xlsx data/out      # the comparison with flat-price homes (numpy, pandas, openpyxl)
node rule.mjs data/out                          # the coin rule
node rule.mjs data/out mask-high                # with high-price hours left out of "usual"
python3 after.py data Tariffs.xlsx              # same homes, same months
```

Add `complete` to the end of the `test.py` line to use only homes with every reading.
