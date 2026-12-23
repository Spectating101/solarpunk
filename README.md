# SolarPunk

**Live page: https://spectating101.github.io/solarpunk/**

What is a clean-energy claim really worth, and what evidence would settle it?

- **Year simulator:** 8,760 real hours of solar from 300 rooftops against a data centre or an office. Counted by the year it can be 100% solar; counted by the hour it is far less.
- **Try to cheat:** tamper with a real solar plant's month, choose the evidence that comes with it, and see how much SPK would be issued.
- **File checker:** screen your own solar CSV in the browser. Nothing is uploaded.
- **Findings:** what plausibility checks catch, what they miss, and why a second record matters.

The checking engine and full studies are in [policy-lab](https://github.com/Spectating101/policy-lab).

SPK runs on public test networks only. It has no monetary value and is not for sale. The independent signatures shown here are simulated: no utility has signed anything for this project yet. This is research software; it does not certify meters or prove fraud.

## Run it

Static files, no build step: `python3 -m http.server` in this folder.

## Data

- Ausgrid solar home electricity data, CC BY 3.0 AU, summed to one fleet (`hours.js`).
- NREL PVDAQ system 2107, October 2023 (`plant.js`).

Code is under the MIT licence.
