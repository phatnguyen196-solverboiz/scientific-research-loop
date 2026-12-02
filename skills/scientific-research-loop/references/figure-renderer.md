# Render reproducible figures

Use Python 3.10 or later. From the skill directory, run:

~~~sh
python -m pip install -r scripts/figure-requirements.txt
python scripts/render_figures.py --recipe assets/figure-example/results.json --out figure-results
python scripts/render_figures.py --verify --recipe assets/figure-example/results.json --out figure-results
python scripts/render_figures.py --recipe assets/figure-example/atlas.json --out figure-atlas
python scripts/render_figures.py --recipe assets/figure-example/comparable-ecdf.json --out figure-ecdf
python scripts/render_figures.py --recipe assets/figure-example/workflow.json --out figure-workflow
python scripts/render_figures.py --recipe assets/figure-example/graphical-abstract.json --out figure-abstract
python scripts/render_figures.py --recipe assets/figure-example/raster.json --out figure-raster
~~~

Keep inputs under the recipe directory and use a fresh output directory per export. After checking at print size, keep the recipe, data or approved data location, captions, and manifest together. The examples use verified denoising measurements, a public sunspot time series, and a labeled simulated raster. [Data provenance by example](../assets/figure-example/data-provenance.json)

## Define a figure

Figure fields are `caption`, `panels`, `ncols`, `size_mm` (width, then height), `dpi`, and `formats`. Defaults are 178 × 115 mm and 300 DPI for raster output. Select settings appropriate for the venue and source resolution. Supported formats: `pdf`, `svg`, `png`, and `tiff`.

For quantitative panels, specify `kind`, `source`, `provenance`, and `unit_of_analysis`. Write `title`, `caption`, `xlabel`, `ylabel`, and units to match the panel's data. `where` matches a CSV column exactly against a string or list of strings. `expected_n` checks the filtered row count. `xlim`, `ylim`, `reference_x`, and `reference_y` take numerical values. `category_labels` supplies display labels for box, violin, bar, and interval groups and heatmap rows. Use line breaks if labels collide. When zooming with a restricted view, describe the omitted range in the caption and supply a full-range figure. Figure-level `alt_text` exports to a separate file.

| `kind` | Field mappings and options |
|---|---|
| `line` | Numeric `x` and `y` columns; `group` and `order` select series. x must strictly increase within each series. `low` and `high` give precomputed uncertainty bounds. Use `step` for stairsteps and `markers` to mark observations. |
| `scatter` | `x`, `y`, and optional `group` and `order`. |
| `paired` | `id` identifies the participant or independent unit. `left` and `right` refer to measurements on the same row; `labels` gives the two condition labels. |
| `histogram` | `y`, `group`, and `order`. `bins` accepts a count, a rule such as `auto`, or shared edges. `density` changes the y-axis from count to density. |
| `ecdf` | `y`, `group`, and `order`. x is the observed value; y is the proportion of units at or below x. Steps are computed from the selected rows. |
| `box`, `violin` | `y`, and optional `group` and `order`. `points` shows spread with fixed-seed horizontal jitter. |
| `bar` | `label`, `y`, and unique categories. Use for counts or meaningful zero-based quantities. |
| `interval` | `label`, `y`, `low`, and `high` point to labels, estimates, and computed lower and upper bounds. |
| `heatmap` | `label`, `columns`, and `color_label`. Common `column_labels`, `cmap`, `vmin`, and `vmax` can be specified for panels with matching units. |
| `image` | `source`, `image_status`, `provenance`, `processing`, and `caption`. Third-party images require `rights`. Observational images may have a `scale_bar` with `units_per_pixel`, `length`, `unit`, and `calibration`. Record crops, composites, and transformations before import. |
| `diagram` | `nodes` use `id`, `label`, `x`, `y`, `w`, and `h` in panel-relative coordinates. `edges` use `from`, `to`, `from_side`, and `to_side`; optionally set `arc`, `label`, and `label_at`. Identify the panel as a diagram in its caption. |

The renderer preserves estimates and bounds from precomputed data. Use specialized analysis software for Kaplan–Meier, ROC/PR, spectra, diagnostics, contours, or spatial models. Depending on structure, pass checked results into points, lines, intervals, or images. Domain-specific conventions, such as a number-at-risk table under a Kaplan–Meier plot, require a suitable domain script. [Choose a figure](scientific-figures.md)

## Submission checks

Set `"audit_profile": "publication"` to reject missing uncertainty descriptions, unexplained out-of-frame data, unexplained rainbow palettes, and undeclared identical images. Older recipes use the default profile. With `"export_panel_data": true`, `panel-*-data.csv` contains exactly the mapped or filtered columns and source row indices. Turn this on only for shareable data. Keep sensitive data and pairing IDs in the internal review copy. Histograms and ECDFs additionally record bin edges and group heights or computed coordinates.

- For intervals or bands, supply `uncertainty` with `kind`, `method`, and `level` where appropriate. Example: `{"kind":"confidence","level":0.95,"method":"Paired bootstrap by independent trace"}`. The caption still identifies the interval and calculation.
- For directly comparable panels, assign the same `x_group`, with `xlim` and `x_unit`; likewise for `y_group`, `ylim`, and `y_unit`. For a shared color scale, use matching `color_group`, `color_unit`, `vmin`, `vmax`, and palette, plus the same `color_center` for diverging palettes. Only group comparable quantities.
- If a zoom or color scale intentionally clips or obscures values, specify `clipping_reason` and describe it in the caption. The manifest counts affected rows or pixels. Set `source_sha256` to check against a frozen source hash.
- Within each figure, the renderer compares hashes of decoded pixel arrays, including type and shape, across 90° rotations and reflections. For intended reuse, add `reuse_reason` to the later panel and explain it in the caption. If the venue requires a raster resolution, set `min_effective_dpi`; it uses original pixels and placement size. Page export DPI can further limit PNG/TIFF. Review cropped, brightened, or lossily compressed images separately. [Duplicate-image research](figure-evidence-review.md)

## Inspect output

- `figure-manifest.json` records source SHA-256, row counts, positions from the first data record after the header, panel settings, renderer version, and output hashes. Check the original source hash in the study record and the displayed values.
- Inspect PDF and PNG at submission width. Check comparison pairs, extremes, bounds, axes, and palette. Use SVG for object editing and vector PDF in LaTeX. Record postprocessing in the recipe or code.
- In LaTeX with `graphicx`, save the figure under the paper directory and use `\includegraphics[width=\linewidth]{figures/main/figure.pdf}`. In Word, insert PNG at submission size and put a real caption underneath. Add alternative text describing what to read from the figure.

See the tool's export and palette documentation. [Matplotlib savefig](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html) · [Matplotlib colormaps](https://matplotlib.org/stable/users/explain/colors/colormaps.html)
