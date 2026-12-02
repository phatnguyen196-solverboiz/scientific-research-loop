# Reader study plan for scientific figures

The study estimates how figures with validation checks and traceability records affect readers' ability to interpret or verify evidence. The repository's software tests introduce known faults and check the output. This plan is for evaluation with actual readers.

## Hypotheses and comparator

Compare figures generated with the v0.2.0 workflow against figures and traceability records from v0.4.0. Match data, questions, display width, figure type, and basic presentation quality across arms. Freeze the materials before recruitment. Ask two separate questions: do reviewed scales and captions improve interpretation of effect direction, magnitude, and uncertainty type? Do per-panel records help readers recover the correct run, condition, and data rows? Use the same assignment plan for both, with one primary and one secondary endpoint.

## Participants, materials, and endpoints

- Randomize individual readers to parallel arms. Stratify by reading experience or discipline if the sample allows. Each person reads multiple figures but sees only one version of each case. Shuffle the order. Use questions and materials held out from software development.
- The **primary endpoint** is each reader's proportion of correct verification answers. If the question calls for run, condition, and statistic, all three must be correct. Two graders use a frozen key and masked arm codes. Document disagreement resolution.
- **Secondary endpoints** include correct interpretation of effect direction and interval type, time to locate evidence, false alerts on legitimately reused images, and missed-error rate. Distinguish genuine values attributed to the wrong source, wrong units, restricted display ranges, flipped or rotated images, and cropped or brightness-adjusted images. Include valid and ambiguous cases.

## Analysis and integrity

Pilot with different figures to estimate variability, completion time, and dropout. Use desired interval precision or the minimum meaningful improvement to choose reader and figure counts before opening the evaluation set. Analyze at the reader level. If modeling question-level outcomes, account for clustering by person and figure. Report the difference in accuracy and its uncertainty interval, secondary outcomes, missing data, and departures from the plan. When figures and records are evaluated together, interpret the result as an effect of the package. A factorial design could separate the components in a follow-up.

Complete ethics review, consent, and data-storage requirements before recruiting. Record the material versions, randomization, exclusion criteria, answer key, handling of dropout, sample size, stopping rules, and analysis in an independently timestamped record before evaluation. Share materials and answers only where you have the rights.

Experiments on graphical perception and uncertainty interpretation provide precedent for evaluating visual encodings. [Heer and Bostock](https://idl.uw.edu/papers/crowdsourcing-graphical-perception) · [Correll and Gleicher](https://pmc.ncbi.nlm.nih.gov/articles/PMC6214189/)
