# Reviewer handoff

## Trace a number to its source

1. Open the manuscript and select the MAE reduction under sparse impulses. Find `spike_gain` in the paper's claim map. The record identifies the run, split, condition, metric, statistic, unit, hash of the source data, and rounding rule. [Claim map](../paper/claim-map.json)
2. Open `results.json` for that confirmation run. Find `impulse / mae_gain / mean / amplitude`. Recompute it by averaging the `gain` column for the `impulse` rows in the CSV in the same directory. Compare against the full-precision value before rounding. [Per-series data](../evidence/reference/runs/confirm-001/per_series.csv) · [Metrics](../evidence/reference/runs/confirm-001/results.json)
3. Check the candidate hash in `selection.json` and `confirmed.json`, then inspect the rejected development run. Run `verify` on a local copy with a modified data file to see how the orchestrator reports a mismatch. [Selection decision](../evidence/reference/selection.json) · [Confirmation receipt](../evidence/reference/confirmed.json)
4. Replay the study as documented in the README. Python version, platform, and execution timing can make receipts hash differently across machines. Compare the design, candidate, per-unit data, and conclusion at an appropriate precision. Replay with the same seeds tests computational reproducibility; independent replication needs new observations or samples. [Reproduction commands](../README.md)

## Value and scope of the evidence

The fault challenge baseline only searches for the number in saved outputs. The tested method also matches context and hashes. The faults are purpose-built and include wrong units, conditions, or candidate versions, and a value drawn from the wrong condition. The challenge demonstrates behavior on the disclosed cases only. Estimating an error rate on natural manuscripts requires an independently annotated benchmark. Numerical evidence may be correct and the scientific interpretation still wrong. [Challenge code and data](../evaluation/challenge.py)

To evaluate the manuscript as a methods study, assess the thresholds, the realism of the simulation, possible confirmation-set leakage, dependencies between observations, and selection of the baseline. Code runs with the user's permissions, and hashes check local consistency. If independent evidence custody is needed, place a signed or independently timestamped manifest in a third-party-managed repository. The sample implements research roles as scripts. How well LLMs perform as lead or critic remains a research question.

## Records to confirm before submission

The listed authors should check the manuscript against the venue's current guidance and document actual contributions, AI use, competing interests, and funding. Verify permission to release the data, quote the cited works, and share the code. If follow-up research involves people, personal data, or a process subject to ethics oversight, establish the legal or governance basis and any necessary approvals. The sample package uses simulations and a public astronomical time series. [Data record](../studies/denoising/DATA.md) · [Integrity workflow](../skills/scientific-research-loop/references/integrity.md)
