# Cross-check registered outcomes against the manuscript

After generating `claim-map.json`, use `scripts/audit_outcomes.py` to match each outcome to the confirmation receipt, measured values, and manuscript location. Development results or results from a different run do not satisfy confirmation endpoints. Report negative outcomes with their registered threshold and pass/fail status. If the confirmation split was not opened or a technical failure prevented measurement, record the reason and mark it as unmeasured.

~~~sh
python skills/scientific-research-loop/scripts/audit_outcomes.py \
  --study studies/denoising --run evidence/reference \
  --claim-map paper/claim-map.json --crosswalk paper/outcome-crosswalk.json \
  --out runs/outcome-review.json
~~~

- Primary outcomes come directly from `gates` in the frozen protocol. Register new secondary outcomes in `reporting_endpoints` before freezing. Each entry includes `id`, `condition`, `metric`, `stat`, and `unit`.
- For an older protocol that described endpoints in prose, use a crosswalk that associates the protocol hash with the declaration's location. Disclose that mapping happened after the study. The repository example maps adjacent impulses, the astronomical series, and the removal of smoothing. Its primary quantitative thresholds are in the original protocol.
- To omit a measured secondary endpoint for a practical reason, supply a JSON file to `--dispositions` that maps the ID to the specific reason. The record includes both the omission and the reason. Measured primary endpoints require a manuscript location. Investigate missing evaluator outputs.
- Read `outcome-audit.json` alongside the paper. The technical record verifies settings and numbers. Reviewers still need to judge whether the prose interprets results correctly and the statistical choices fit the design.

The reporting example retains secondary results and unmeasured cases. [Chan et al. on comparing protocols and publications](https://jamanetwork.com/journals/jama/fullarticle/198809)
