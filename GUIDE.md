# Scientific Research Loop

An orchestrator for quantitative experimental research, from selecting a question to compiling a manuscript whose numbers can be verified individually. The ideator proposes questions, the lead ranks them and explains the decision, the designer reviews the design, the proposer revises candidates, the critic looks for counterevidence, and the writer uses the saved results. A run can conclude that the evidence is insufficient.

This software coordinates six research roles around a frozen evaluation protocol, with ideation available as a separate step for operator review. A bounded development loop can promote one candidate to a reserved confirmation run. Manuscript claims resolve against the run, candidate, condition, statistic, unit, and source artifact. The release includes a reproducible offline signal-denoising case and a finite fault-injection challenge for the claim checker.

## Read or run the example

- **Read the methods paper**, including its results, counterevidence tests, and limitations. [PDF](paper/manuscript.pdf) · [LaTeX source](paper/manuscript.tex) · [Claim traceability map](paper/claim-map.json)
- **Evaluate the sample study** using the protocol, candidate selection decision, and per-series results. [Design](studies/denoising/design.md) · [Selection decision](evidence/reference/selection.json) · [Per-unit data](evidence/reference/runs/confirm-001/per_series.csv)
- **Use the agent skill** or integrate individual steps into your own project. [Skill](skills/scientific-research-loop/SKILL.md) · [Workflow](skills/scientific-research-loop/references/workflow.md) · [Lead reasoning charter](skills/scientific-research-loop/references/lead-charter.md)

Run the commands from the repository root with Python 3.10 or later. The reference case was run with Python 3.12.14. All default roles in this case use deterministic local programs. Computation and the Markdown and LaTeX outputs require only the Python standard library.

~~~sh
python run.py verify --study studies/denoising --out evidence/reference
python run.py cycle --study studies/denoising --out runs/first
python run.py verify --study studies/denoising --out runs/first
python evaluation/challenge.py --run runs/first --output runs/first-faults.json
python paper/build.py --run runs/first --destination runs/manuscript
python -m unittest discover -s tests -v
~~~

To compile a PDF, install Tectonic or XeLaTeX on `PATH` and run `python paper/build.py --run runs/first --destination runs/manuscript --pdf`. Tectonic may download TeX packages on first use. Use a new directory, such as `runs/second`, for each replay. The lock journal protects the history of earlier runs.

## A verifiable decision

### Scientific figures and charts

The renderer accepts JSON recipes and CSV data or raster images. Exported figures include captions, SHA-256 checksums, sources, and the number of rows used per panel. The examples include confirmation-result charts, a chart atlas, a workflow diagram, a graphical abstract, and simulated raster imagery. [Results figure](figures/results/figure.pdf) · [Chart atlas](figures/atlas/figure.pdf) · [Research workflow diagram](figures/workflow/figure.pdf) · [Graphical abstract](figures/graphical-abstract/figure.pdf) · [Renderer guide](skills/scientific-research-loop/references/figure-renderer.md)

Version 0.3.0 adds checks for comparable scales, limits that obscure data, uncertainty interval types, and pixel-identical images. Exporting each panel's data table makes the displayed values easier to cross-check. Use `--verify` to verify the rendered image, recipe, and source files. [Review of six original studies](skills/scientific-research-loop/references/figure-evidence-review.md) · [Example with two ECDFs on a shared scale](figures/comparable-ecdf/figure.pdf)

Version 0.4.0 also detects pixel-identical images after flips or right-angle rotations and records where each confirmation outcome is reported. The examples retain control and sensitivity results. [Manuscript outcome audit](paper/outcome-audit.json) · [Reader-study plan](evaluation/reader-study-plan.md)

~~~sh
python -m pip install -r skills/scientific-research-loop/scripts/figure-requirements.txt
python evaluation/prepare_figure_demo.py
python skills/scientific-research-loop/scripts/render_figures.py --recipe skills/scientific-research-loop/assets/figure-example/results.json --out runs/figures
~~~

### Reference experiment results

The sample asks whether a filter can lower mean absolute error (MAE) under impulse noise while preserving accuracy under Gaussian noise. The lead must state a competing explanation, a test that distinguishes it, and an observation that would refute the conclusion. The first development run used a moving median. It helped under impulse noise but failed the Gaussian condition. The next candidate replaced only points far from the local median before averaging. It met both criteria and was frozen before confirmation. [Protocol](studies/denoising/protocol.json) · [Failed development run](evidence/reference/runs/dev-001/receipt.json) · [Confirmation results](evidence/reference/runs/confirm-001/results.json)

Across 96 confirmation series, MAE under impulse noise fell by an average of **0.08065** amplitude units relative to a moving average, with a 95% bootstrap interval of **[0.07607, 0.08490]**. Under adjacent clustered impulses, the reduction was only **0.00256**. A second example uses the observed shape of a sunspot series with simulated noise added. Its result is conditional on that historical series. [Data source and processing](studies/denoising/DATA.md)

| Design decision | Implementation evidence |
|---|---|
| Tie each metric to the exact candidate version, run, split, condition, unit, and statistic | Both methods accepted the two valid examples in the constructed fault set. Checking the full context rejected 9/9 invalid examples; the baseline that only matched numbers rejected 1/9. [Fault cases](evaluation/faults.json) |
| Freeze confirmation conditions and retain failed candidates | The registered lower bound for each metric is checked against the same protocol during selection and confirmation. [Orchestrator implementation](skills/scientific-research-loop/scripts/researchloop/ledger.py) |
| Let the lead examine criticism and stop when evidence is insufficient | Role exchanges, the selection decision, and the final review are saved separately. [Example messages](evidence/reference/messages) · [Final lead review](evidence/reference/lead-review.json) |

The workflow was informed by 11 files from specific commits in seven repositories. The cross-reference distinguishes inherited ideas from new implementation. The current experiment measures verification and selection in a small task. Broad comparisons across agents, models, or fields need separate data and evaluation designs. [Sources and design decisions](skills/scientific-research-loop/references/repo-files.md)

## Bring another study into the orchestrator

1. Create a separate directory using `studies/denoising` as a template. In `brief.json`, list ideas, the latest evidence, exclusion criteria, and resources. The lead selects an `idea_id` with a testable question. The designer and study owner finalize the corresponding protocol before freezing it.
2. In `protocol.json`, declare the baseline, independent unit, selection criteria, stopping conditions, and scientifically meaningful thresholds. Point `runner` to the evaluation program. List files that affect measurement in `frozen_files`, including the data, preprocessing, imported code, and claim catalogue. Split by participant, time, location, or another sampling unit appropriate to the field.
3. The evaluator accepts `--protocol`, `--method`, `--output`, `--split`, and `--run-id`. It writes per-unit results and a `results.json` with `run_id`, `split`, `candidate_sha256`, and a list of `observations`. Each observation includes `condition`, `metric`, `stat`, `unit`, and `value`. Bind the quantitative statements in `claims.json` to the correct run and all four identifying fields.
4. Configure the roles in `agents.json`. Each adapter reads one JSON object from stdin and writes one to stdout. To use a compatible chat service, copy the example configuration and replace only `roles.critic` with the block below. Set `RESEARCH_CHAT_URL` to the complete chat-completions endpoint, `RESEARCH_MODEL` to the server's model name, and `RESEARCH_API_KEY` in the environment when needed. The example assumes the study directory is `studies/your-study`. [Role contracts](skills/scientific-research-loop/scripts/researchloop/agents.py) · [HTTP adapter](adapters/chat_completions.py)

~~~json
{
  "argv": ["{python}", "{study}/../../adapters/chat_completions.py"],
  "timeout": 120
}
~~~

Configure the five core roles, then add `ideator` if you want the agent to broaden the list of topics. For an open-ended question, use `prepare` to stop once the lead records its ranking. Review the selected idea, finish the protocol, and use `--proposal` to carry the reviewed proposal unchanged into the experiment.

~~~sh
python run.py prepare --study studies/denoising --out runs/ideas
python run.py cycle --study studies/denoising --out runs/reviewed --proposal runs/ideas/research-proposal.json
~~~

The operator manages external service budgets and data permissions. External adapters run with the permissions of the Python process. For a confidential confirmation split, run the evaluator and data store on separately access-controlled infrastructure. Online model adapters were not evaluated in the reference case.

## Publication and reuse

The listed authors are responsible for confirming contributions, funding disclosure, conflicts of interest, sharing rights, research ethics, and the venue's AI rules. The bundled material is a draft methods paper and an evidence package for review. Original code is distributed under MIT. Separate information for the public data series appears in its source record. [Reviewer handoff](docs/reviewer-handoff.md) · [Scientific integrity](skills/scientific-research-loop/references/integrity.md) · [License](LICENSE) · [Software citation](CITATION.cff)
