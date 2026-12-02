---
name: scientific-research-loop
description: Coordinate empirical research from ideation, design, and testing to a LaTeX/PDF manuscript. Select, build, and validate traceable charts, observational images, diagrams, and multi-panel figures.
---

# Coordinate empirical research

Start with the researcher's question and the kind of evidence that can answer it. If real data are unavailable, prepare a protocol or run a clearly labeled simulation where appropriate. Distinguish literature synthesis, simulation with known ground truth, and evaluation on observational data.

1. Read [how the lead makes decisions](references/lead-charter.md). Document the nearest prior work, a testable gap, a competing hypothesis, a falsification test, a comparator, and the reason for selecting the idea. Respect the user's constraints on field, data, budget, and submission venue.
2. Follow the [operating workflow](references/workflow.md). Freeze the protocol and evaluation data before selecting a candidate. Record assumptions, measurements, a meaningful effect size, uncertainty, secondary checks, independent units, and budget. Pilot on development data. Specify each role's inputs and completion criteria.
3. After every run, retain the code, parameters, inputs, versions, raw data, results, and rationale for moving on. Revise a mechanism only with an explanatory hypothesis. Allow stopping for insufficient evidence, technical failure, budget exhaustion, or a negative result. Reserve confirmation for the exact frozen candidate. Distinguish replay on the same data from independent replication.
4. Read [integrity and publication](references/integrity.md) during design and before exporting the manuscript. Source each result from an identifiable measurement. Separate interpretation from observations, verify that sources support the claims, and record counterevidence. Export in the format the user or venue requires and inspect every PDF page. For frozen protocols, use the [outcome-to-manuscript audit](references/outcome-reporting.md). Check that the draft covers confirmation outcomes that passed, failed, or were not measured, and explain excluded secondary outcomes.
5. When designing or editing figures, read [scientific figure selection and checks](references/scientific-figures.md). Plot verified data. Label observational images, simulations, and illustrations distinctly. Use the [figure renderer](references/figure-renderer.md) and the submission validation settings. For domain-specific figures, use a suitable library and retain the same traceability requirements. Consult [evidence from original studies](references/figure-evidence-review.md) when deciding how to show uncertainty or compare panels.
6. Use `python <skill-path>/scripts/loop.py --help` to run the research loop, and `python <skill-path>/scripts/export_paper.py --help` to export the paper. Both scripts use the Python standard library. PDF output requires Tectonic or XeLaTeX. The figure renderer has separate dependencies.
7. To trace design origins, see [files consulted across seven repositories](references/repo-files.md). The sample study's thresholds, filters, and replicate counts apply to that example only.
