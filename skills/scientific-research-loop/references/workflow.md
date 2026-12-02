# Workflow from idea to manuscript

| Stage | Research decision | Record for independent review |
|---|---|---|
| Explore and select ideas | Compare ideas by the question's value, closest evidence, feasibility, and value of a negative result | Searches, timestamps, sources, passages or pages, selection decision, and rejected ideas |
| Design | State the main and competing hypotheses, independent unit, strong comparator, metric, meaningful threshold, failure criteria, and budget | Versioned protocol, data origin and rights, split rules, evaluation code, and analysis plan |
| Pilot | Use development data to check execution, measurement reliability, edge cases, missing data, and baseline behavior | Input checks, sample outputs, costs, and any pre-freeze design changes |
| Develop | Each trial tests one change, with a prediction and a result that would cause the team to reject it | All branches, settings, SHA-256 hashes, failures, per-unit data, critiques, and reasons to continue or stop |
| Confirm | Freeze the exact qualifying candidate. Evaluate only once on the registered confirmation split | Selection, version identity, receipts, primary metrics, and secondary checks |
| Review and reproduce | Compare with the baseline, ablate components, vary conditions, and find a counterexample. Check with a clean replay and propose replication on an independent sample | Sensitivity results, errors, disagreements, negative findings, and scope of inference |
| Write and export | Start with verified result tables, then methods, discussion, introduction, and finally the abstract | Manuscript, claim-to-run map, LaTeX, PDF, references, and disclosures |

Plan figures alongside result tables. Choose by claim, analysis, and independent unit. Use the [scientific figure guide](scientific-figures.md) to check every panel, including negative and supplementary results. Keep editable sources, exports, captions, and traceability records alongside the manuscript. [Renderer commands and examples](figure-renderer.md)

## Choose the next test

The design can change before the pilot if the version is recorded. At the start of development, freeze evaluation data, baseline, scoring code, and selection criteria. The practical goal may be a minimum benefit or noninferiority. Choose direction and units for the difference before seeing results. Split time series by time or a suitable independent unit. For repeated images or measurements of the same individual, split by individual and estimate error at that level. Base sample size on target power or precision, or explain exploratory resource constraints.

Keep tool scores, effect size, uncertainty, and practical importance separate. For multiple confirmatory tests, register multiplicity handling or the order of criteria. Label additional tests devised after seeing results exploratory. If budget or informative experiments run out, summarize the available findings. For qualitative designs, use coding criteria, consistency checks, and disconfirming evidence in place of numerical thresholds. The bundled Python runner is for quantitative experiments.

## Run with Python

From the repository root, use Python 3.10 or later. Use a fresh output directory per replay. For a separately installed skill, substitute the path to `scripts/loop.py` for `run.py`. Keep private data on approved infrastructure.

~~~bash
python run.py cycle --study studies/denoising --out runs/first
python run.py verify --study studies/denoising --out runs/first
python paper/build.py --run runs/first --destination runs/manuscript --pdf
~~~

For a broad research direction, run `prepare --study <study-directory> --out runs/ideas` to save `research-proposal.json` and pause for a review of sources, data rights, and the plan. Once the protocol matches the approved idea, run `cycle --proposal runs/ideas/research-proposal.json` with a fresh output directory. The command saves Markdown and LaTeX under `manuscript/`.

For manual control, use `freeze`, `dev --method methods/name.json --reason "..."`, `select --run-id dev-001 --reason "..."`, and `confirm` with `--study` and `--out` on each invocation. `verify` checks digests, sources, candidate links, and the sealed manuscript. A failed pilot still uses budget. If confirmation fails after reservation, preserve `runs/confirm-001`. Record the technical failure, disclose its cause, and decide whether a new confirmation sample is needed. After a crash, check the journal and the process owning `.active` before removing a stale lock, and keep a copy of the original state.

## Contract for a new study

- `brief.json` stores `ideas` with an `id`, question, rationale, available evidence, and resources. `protocol.json` stores `study_id`, `idea_id`, `question`, `baseline`, `selection_rule`, `max_dev_runs`, `runner`, `frozen_files`, and `gates`. Include all outcome-affecting data, evaluator code and imports, preprocessing settings, and claim maps in the freeze manifest. Large datasets can use an immutable manifest and per-part hash checks inside the evaluator.
- `agents.json` selects programs for `lead`, `designer`, `proposer`, `critic`, and `writer`, with an optional `ideator`. Each reads one JSON object from stdin with `role`, `instructions`, and `input`, and returns exactly one JSON object on stdout. See the schema in `scripts/researchloop/agents.py` and the repository example. A program may support multiple roles. For model independence, configure a different provider or model for the critic and record name and version. Software role separation alone does not establish independent expert judgment.
- An adapter may propose a new JSON candidate in the study directory. The trusted evaluator interprets it and writes `results.json` and raw per-unit data. Each observation includes `condition`, `metric`, `stat`, `unit`, and `value`. Use a dataset ID or condition to distinguish groups with the same units. If executable code changes between iterations, retain candidate code and dependencies by hash and have the evaluator check them before running.
- In `claims.json`, map token names to `run_id`, `split`, and the four observation dimensions. Use `[[claim_id]]` in the manuscript. Separate development and confirmation results. Also check that the final narrative has the correct direction, interpretation, and source support.
- The sample adapters run offline. With a configured external program or LLM, the runtime passes the role payload, but the program runs with the user process's permissions. For sensitive data or a confidential confirmation split, use separate identities and file permissions, independent data custody, and a separate evaluator service.

## Internal review before submission

Review the design, comparator, negative findings, and per-unit data before the conclusion. For each comment, record its evidence, the decision and rationale, the revision, and its location. Separate hash-matching replay from independent replication on different data or at another lab. Check the official venue site for current templates, page limits, anonymization requirements, and AI policies.
