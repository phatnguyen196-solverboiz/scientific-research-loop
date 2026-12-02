# Denoising experiment design

## Question and unit of inference

Does an impulse-screening filter reduce paired MAE relative to a five-point moving average while preserving accuracy under Gaussian noise to the specified degree? Each seed generates a series and noise or adds noise to the fixed historical series. Each method receives exactly the same input. MAE is computed after removing three points from each end. Time points in one series are not treated as independent samples. [Executable protocol](protocol.json) · [Generation and evaluation code](simulate.py)

## Choices made before inspecting confirmation results

- **Comparator.** A centered five-point moving average with edge replication. The first development candidate uses a five-point moving median. A competing explanation is that general smoothing may produce most of the benefit.
- **Sources of variation.** Synthetic series contain 160 points and two sine waves with seed-dependent periods and phases. Gaussian noise has standard deviation 0.18. Each point has probability 0.07 of initiating an impulse with uniformly drawn magnitude between 1.5 and 2.5 and random sign.
- **Selection and stopping.** Development uses 32 seeds from 2000 through 2031; confirmation uses 96 seeds from 8000 through 8095. Run at most three development trials. Freeze the first candidate meeting both criteria and approved by the critic and lead. Reserve one trial for confirmation.
- **Effect and interval.** The per-series effect is baseline MAE minus candidate MAE. Estimate the mean paired effect. Bootstrap with replacement for 2,000 draws at the seed level. Use the linearly interpolated 2.5th and 97.5th percentiles for the percentile interval. Each condition has its own fixed bootstrap seed.
- **Decision.** The lower bound of the 95% interval must be at least 0.035 amplitude units under impulse noise and at least −0.002 under Gaussian noise. Both criteria must pass. These are locally preregistered illustrative engineering thresholds. Their suitability for a real application requires evidence about the costs of errors in that application. No simultaneous-coverage claim is made.
- **Secondary checks.** Test adjacent impulse pairs, ablate the selected candidate's final averaging step, and repeat on the shape of the historical sunspot series. Use secondary observations to assess scope. [Historical series provenance](DATA.md)

## Interpretation of the bundled run

The moving median reduced error under isolated impulses, but its lower bound in the Gaussian condition was −0.01980, below the −0.002 threshold. The next run used a local three-point median to replace samples deviating by more than 0.8, then applied the original baseline's five-point average. After selection, the orchestrator confirmed the exact candidate file saved in development. Improvement was much smaller under adjacent impulse pairs, an empirical counterexample to the interpretation that the filter handles all impulse noise well. [First development run](../../evidence/reference/runs/dev-001/receipt.json) · [Selected candidate](methods/screen-mean5.json) · [Confirmation results](../../evidence/reference/runs/confirm-001/results.json)

Seeds are assigned to separate splits but published in the protocol for reproduction. Local locking provides evidence of what was used in a run. Independent timestamped preregistration, evaluation in an independent lab, or power calculations for a real study require separate records. This is a methodological feasibility example; sample sizes and thresholds are illustrative.
