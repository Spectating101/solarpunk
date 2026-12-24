# How often is the Measure page fooled by chance?

The limits in `PLAN.md` were written before the first run. `RESULT.md` has the answers, including the weaker short claims.

From this folder, with the Ausgrid files and temperatures described in `../usual-use/README.md`:

```sh
python3 dump.py              # homes and spare-hour patterns, written here
node run.mjs Viking 100      # also Lochluichart and solar
node short.mjs               # claims of one to three months
```
