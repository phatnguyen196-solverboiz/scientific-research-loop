# Scientific Research Loop

Scientific Research Loop coordinates six research roles from question selection to a manuscript whose numerical claims can be checked against saved results. The workflow freezes the evaluation protocol, records failed candidates, and takes one selected candidate into a held-out confirmation run. Each claim identifies its run, candidate, condition, statistic, unit, and source artifact.

## Reproduce the example

The reference study asks whether a filter can reduce mean absolute error under impulse noise while preserving accuracy under Gaussian noise. A moving median failed the Gaussian criterion during development. The next candidate passed both criteria and was frozen before confirmation. Inspect the [protocol](studies/denoising/protocol.json), [selection decision](evidence/reference/selection.json), and [confirmation results](evidence/reference/runs/confirm-001/results.json).

From the repository root, use Python 3.10 or later. These commands verify the included evidence, reproduce the study in a fresh directory, and build a manuscript. The reference run uses deterministic local programs and requires no model API key.

```sh
python run.py verify --study studies/denoising --out evidence/reference
python run.py cycle --study studies/denoising --out runs/first
python run.py verify --study studies/denoising --out runs/first
python paper/build.py --run runs/first --destination runs/manuscript
```

## Inspect the evidence

- Follow a number from the [methods paper](paper/manuscript.pdf) through its [claim map](paper/claim-map.json) to the [per-series measurements](evidence/reference/runs/confirm-001/per_series.csv).
- Inspect the [fault-injection cases](evaluation/faults.json) to see which mismatches the claim checker was tested against.
- Use the [figure guide](skills/scientific-research-loop/references/figure-renderer.md) to render charts from recipes and verify their data sources.
- Start a different study with the [agent skill](skills/scientific-research-loop/SKILL.md). The [full Vietnamese guide](GUIDE.vi.md) covers evaluator inputs, adapter configuration, figures, and publication.
