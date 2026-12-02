# Data provenance

## Historical observations

`data/sunspots.csv` contains 309 annual observations from 1700 to 2008. `YEAR` is the year; `SUNACTIVITY` is sunspot activity in the series distributed by statsmodels. Its metadata credits the National Geophysical Data Center and identifies the data as public domain. This repository retains the exact 2,944 bytes of the CSV at commit `054a626210d919ebdd6296fa6b8d895f767bd544` in statsmodels v0.14.4. [Original CSV](https://github.com/statsmodels/statsmodels/blob/054a626210d919ebdd6296fa6b8d895f767bd544/statsmodels/datasets/sunspots/sunspots.csv) · [Provenance and usage rights](https://github.com/statsmodels/statsmodels/blob/054a626210d919ebdd6296fa6b8d895f767bd544/statsmodels/datasets/sunspots/data.py)

The original SHA-256 is `f67889b1d9002cd5227f0e0ef54e35b419cdd85a31279adef6f73fb41e5c0a9b`. Recompute it from the repository root:

~~~sh
python -c "import hashlib,pathlib; print(hashlib.sha256(pathlib.Path('studies/denoising/data/sunspots.csv').read_bytes()).hexdigest())"
~~~

The evaluator checks that years are consecutive and standardizes the entire fixed series by its population mean and standard deviation. It adds one independent noise realization per seed, runs both methods on the same input, and compares them with the original observed series. MAE in the `sunspots` condition is measured in standard deviations of the original series. This processing supports an offline signal reconstruction experiment. Temporal forecasting would require a different design and standardization.

## Simulation components

The `gaussian`, `impulse`, and `burst` conditions use synthetic signals with known ground truth. Each seed generates two sine components, Gaussian noise, and impulses according to the design. The `burst` condition puts same-sign noise on two consecutive samples. The `sunspots` condition uses the observed shape with artificial errors. The historical time series is the only externally sourced data. [Evaluator](simulate.py) · [Frozen parameters](protocol.json)

## Generated files

Each `per_series.csv` contains one row for each condition–seed pair. `baseline_mae`, `candidate_mae`, and `without_final_mean_mae` share a unit within each condition. `gain` is `baseline_mae − candidate_mae`; positive values indicate error reduction. In Gaussian and impulse conditions, results use the amplitude units of the signal. Output file hashes appear in the neighboring `receipt.json`.
