# An evidence-bound workflow for paired denoising experiments

Research artifact | author review pending

## Abstract

We evaluated a bounded research workflow with a paired denoising task. The registered joint verdict was supported.

## Introduction

Autonomous experiments require traceable data and a way to separate development from confirmation [1]. We examined that separation in a signal denoising case.

## Methods

We paired each candidate and the moving-average baseline on the same input trace. Separate seed ranges were reserved for development and confirmation. The independent resampling unit was an entire trace [5].

## Results

On the untouched split the mean paired MAE gain was 0.0806 under impulses and -0.0001 under Gaussian noise.

## Discussion

The clean-noise guard addresses damage caused by a filter that improves an impulsive condition. The registered burst stress test probes an adjacent-outlier failure mechanism.

## Limitations

The demonstration uses deterministic role adapters and controlled perturbations of reference curves.

## Conclusion

The experiment demonstrates an auditable decision path within the declared simulation. Transfer to field recordings requires new observations.

## AI and data disclosure

The reference adapters are scripted. A human must review authorship, claims, venue policy and release decisions.

## References

1. T. Ifargan, L. Hafner, M. Kern, O. Alcalay and R. Kishony. Autonomous LLM-Driven Research: From Data to Human-Verifiable Research Papers. NEJM AI, 2025. [doi:10.1056/AIoa2400555](https://doi.org/10.1056/AIoa2400555).

2. Y. Yamada et al. The AI Scientist-v2: Workshop-Level Automated Scientific Discovery via Agentic Tree Search. 2025. [arXiv:2504.08066](https://arxiv.org/abs/2504.08066).

3. Y. Song et al. PaperOrchestra: A Multi-Agent Framework for Automated AI Research Paper Writing. 2026. [arXiv:2604.05018](https://arxiv.org/abs/2604.05018).

4. M. Alfaqeeh et al. Beyond fabrication: Misattributed numbers in papers written by AI research agents. 2026. [arXiv:2610.38691](https://arxiv.org/abs/2610.38691).

5. T. P. Morris, I. R. White and M. J. Crowther. Using simulation studies to evaluate statistical methods. Statistics in Medicine 38, 2074–2102, 2019. [doi:10.1002/sim.8086](https://doi.org/10.1002/sim.8086).

6. B. Efron. Bootstrap Methods: Another Look at the Jackknife. Annals of Statistics 7, 1–26, 1979. [doi:10.1214/aos/1176344552](https://doi.org/10.1214/aos/1176344552).

7. Statsmodels contributors. Yearly sunspots data 1700–2008. Public-domain NGDC annual observations, statsmodels v0.14.4 dataset. [Versioned data and provenance](https://github.com/statsmodels/statsmodels/tree/v0.14.4/statsmodels/datasets/sunspots).
