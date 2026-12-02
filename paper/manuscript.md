# Tracing numerical claims through iterative research

Computational methods study · Denoising and claim verification

## Abstract

A number can appear in an experiment log and still support the wrong claim. We present a research workflow that binds each reported estimate to a specific run, data split, candidate, condition, metric, statistic and unit. A controlled denoising study exercises idea selection, a rejected candidate, a revision and a single held-out evaluation. The selected filter reduced mean absolute error by 0.0806 amplitude units under sparse impulses (percentile interval 0.0761 to 0.0849). Its advantage shrank to 0.0026 with adjacent bursts. In a deliberately constructed set of attribution errors, contextual verification rejected 9 of 9 invalid records. A numeric membership check rejected 1. These experiments establish behavior on specified inputs and fault cases. They leave the quality of autonomous scientific judgment open.

## Research question and related work

Suppose a draft describes a held-out improvement, but its number came from a development trial. The underlying measurement may be genuine. Reproducing the arithmetic can therefore miss the error. Prior work has linked quantitative claims back to analysis code [1], explored branching experiment search [2] and separated manuscript drafting from experiment execution [3]. Analyses of agent-written papers have also identified numerical misattribution across artifacts [4].

We ask two operational questions. Can an orchestrator retain a failed attempt, revise a method and reserve confirmation for the frozen candidate? Can the manuscript checker distinguish a valid result from the same value attached to another experiment? We evaluate these questions separately. Filter performance supplies a measurable research task. Controlled record substitutions test the reporting mechanism.

## A decision record with an evidence trail

The ideator distinguishes possible contributions from evidence gaps. The lead ranks these questions and states a rival explanation, a falsifier, a discriminating test and the scope of the claim. A designer reviews the protocol. The proposer and critic exchange a hypothesis and objections. Promotion requires the critic and lead to advance the candidate and the registered numeric gates to pass. The runner archives each trial and grants one confirmation slot per study ledger. A writer resolves result placeholders against that ledger. The demonstration uses deterministic role adapters, which permit an exact replay of these choices.

## Experimental design

The primary estimand is the mean paired decrease in mean absolute error (MAE): baseline MAE minus candidate MAE on the same noisy trace. A positive value indicates an improvement. We prespecified a meaningful decrease of 0.035 amplitude units under sparse impulses and a tolerated decrease in performance of 0.002 under Gaussian noise alone. A candidate qualified only when the lower endpoint of its 95% interval was at least 0.035 and −0.002 in the respective conditions. These are engineering tolerances for this example. A field deployment would require application-specific tolerances.

Each synthetic trace contains 160 samples from the sum of two sinusoids. Amplitudes are fixed at 0.85 and 0.25. Independent phases and periods vary by seed. Gaussian errors have standard deviation 0.18. Each sample in the impulse condition has probability 0.07 of receiving a random signed displacement with magnitude uniform from 1.5 to 2.5. Matched conditions use the same seed-specific signal and Gaussian perturbations. Seed ranges beginning at 2000 and 8000 supply 32 development traces and 96 confirmation traces, respectively.

The baseline is a centered five-point moving average. The first candidate applies an unconditional five-point median. The revision replaces each sample with its local three-point median only when their absolute difference exceeds 0.8, then applies the baseline average. Both filters replicate endpoints, and scoring excludes three samples at each end. The first candidate to pass both development gates and both role decisions is frozen. The budget permits at most three development trials and one confirmation.

## Variation and secondary analyses

We estimate uncertainty by resampling independent traces with replacement and taking the 2.5th and 97.5th percentiles of 2,000 paired bootstrap means [6]. Pairing preserves the shared input for both filters. Time points within a trace remain together. The intervals quantify variation under this generator. The two primary gates must pass jointly. We report secondary intervals descriptively, without a simultaneous coverage claim. The design follows the simulation reporting distinction between data generation, estimands and performance measures [5].

A stress test extends each generated impulse to the next sample, where a local median can retain the disturbance. An ablation removes the final averaging stage from the selected filter. An external-shape test uses the public annual sunspot series from 1700 through 2008 [7]. We standardize that single observed series to unit population standard deviation and add independent, artificial perturbations over the confirmation seeds. Here the target is the archived observation itself. These intervals condition on one historical series and measure recovery from injected errors.

## Development and held-out results

The median candidate passed the impulse-benefit gate with a development lower bound of 0.0594, but its Gaussian lower bound was -0.0198. This trace-level loss triggered revision. Selective screening preserved the moving average on typical Gaussian samples. It passed both development gates and advanced to the reserved confirmation split. Both held-out lower bounds cleared their respective thresholds.

**Table 1. Paired error on the confirmation split**

| Condition | Baseline MAE | Selected MAE | Mean gain | 95% interval |
|---|---|---|---|---|
| Gaussian only | 0.0679 | 0.0679 | -0.0001 | -0.0002 to 0.0000 |
| Sparse impulses | 0.1619 | 0.0813 | 0.0806 | 0.0761 to 0.0849 |
| Adjacent bursts | 0.2695 | 0.2670 | 0.0026 | 0.0006 to 0.0044 |
| Sunspot reference | 0.3427 | 0.3046 | 0.0381 | 0.0354 to 0.0407 |

The synthetic rows use signal amplitude units. The sunspot row uses standard deviations of its historical reference, so its effect size has a different scale. Each interval refers to the paired gain, rather than to either filter's marginal error.

![Paired decreases in mean absolute error](effect-intervals.svg)

Paired MAE decrease in synthetic signal amplitude units. Points show mean decreases and horizontal bars show 95% percentile intervals. Intervals close to zero can be smaller than the plotted marker.

## What the ablation explains

With sparse impulses, screening alone produced MAE 0.1565, compared with 0.0813 after smoothing. On the historical reference, screening alone reached 0.1926, compared with 0.3046 after smoothing. Thus the same averaging step that helped on the simulated traces increased reconstruction error on the historical shape. Both the burst stress test and this reversal narrow the case for transfer to other signals.

## Claim-attribution experiment

We supplied correct records and deliberately altered their run, split, condition, statistic, unit, candidate hash or file digest. Additional cases copied a value from the clean condition or introduced a value absent from the outputs. The baseline accepted any number observed in the archived results. The contextual check compared a submitted record with the registered claim and verified its supporting artifact. Each verifier saw the same cases.

## Verification results and interpretation

**Table 2. Deterministic outcomes on the designed fault set**

| Verifier | Valid records accepted | Invalid records rejected |
|---|---|---|
| Numeric membership | 2 / 2 | 1 / 9 |
| Context-bound verification | 2 / 2 | 9 / 9 |

Checking whether a number exists catches an invented value. It leaves errors that preserve an observed value. The contextual check rejected each included corruption, which tests the implemented matching rules. The challenge was designed from those rules. Its counts give no estimate of sensitivity to naturally occurring errors, and they do not quantify how often a language model makes such mistakes.

## Scope and limitations

A fully consistent record can still express the wrong scientific question. An author can register an inappropriate claim, omit a competitor or interpret a source too strongly. Hashes detect changes relative to retained records. A party able to replace both the records and their anchors can defeat this check. Local seed separation also relies on the evaluator respecting the declared split. Trusted timestamping, access-separated evaluation and domain-expert review would strengthen a higher-stakes deployment.

The benchmark uses a single denoising family, a fixed trial budget and scripted adapters. Model choice, human revision time and real-world fault prevalence remain unmeasured. A useful next study would prospectively compare fixed-budget teams on externally held tasks, with blinded reviewers adjudicating claim support and scientific novelty before reading workflow assignments.

## Reproducibility and disclosure

The release includes the protocol, role messages, rejected and selected trials, per-trace errors, executable fault cases and the manuscript claim map. The reference pipeline uses the Python standard library. Replaying the same seeds checks computation; independent field measurements would test generalization. AI assistance was used to design and implement the artifact and draft this paper. The study uses synthetic signals and a public-domain astronomical series, with no human participant records.

## Conclusion

In this study, retaining a failed control condition changed the selected method. Binding numbers to their experimental context then made misattribution detectable in the designed challenges. Together these mechanisms give a reviewer concrete decisions and measurements to inspect.

## References

1. T. Ifargan, L. Hafner, M. Kern, O. Alcalay and R. Kishony. Autonomous LLM-Driven Research: From Data to Human-Verifiable Research Papers. NEJM AI, 2025. [doi:10.1056/AIoa2400555](https://doi.org/10.1056/AIoa2400555).

2. Y. Yamada et al. The AI Scientist-v2: Workshop-Level Automated Scientific Discovery via Agentic Tree Search. 2025. [arXiv:2504.08066](https://arxiv.org/abs/2504.08066).

3. Y. Song et al. PaperOrchestra: A Multi-Agent Framework for Automated AI Research Paper Writing. 2026. [arXiv:2604.05018](https://arxiv.org/abs/2604.05018).

4. M. Alfaqeeh et al. Beyond fabrication: Misattributed numbers in papers written by AI research agents. 2026. [arXiv:2610.38691](https://arxiv.org/abs/2610.38691).

5. T. P. Morris, I. R. White and M. J. Crowther. Using simulation studies to evaluate statistical methods. Statistics in Medicine 38, 2074–2102, 2019. [doi:10.1002/sim.8086](https://doi.org/10.1002/sim.8086).

6. B. Efron. Bootstrap Methods: Another Look at the Jackknife. Annals of Statistics 7, 1–26, 1979. [doi:10.1214/aos/1176344552](https://doi.org/10.1214/aos/1176344552).

7. Statsmodels contributors. Yearly sunspots data 1700–2008. Public-domain NGDC annual observations, statsmodels v0.14.4 dataset. [Versioned data and provenance](https://github.com/statsmodels/statsmodels/tree/v0.14.4/statsmodels/datasets/sunspots).
