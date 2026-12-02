"""Checks shared scales, figure evidence and audit exports."""
import csv
import hashlib
import json
import math
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked(value, label):
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{label} must contain finite numbers.")
    return value


def source_file(base, name):
    path = (base / name).resolve()
    if not path.is_relative_to(base) or not path.is_file():
        raise ValueError(f"Expected an existing input within the recipe directory: {name}")
    return path


def numeric_fields(panel):
    kind = panel["kind"]
    if kind == "heatmap":
        return {"color": panel["columns"]}
    if kind == "interval":
        return {"x": [panel[k] for k in ("y", "low", "high")]}
    if kind == "paired":
        return {"y": [panel[k] for k in ("left", "right")]}
    if kind in ("histogram", "ecdf"):
        return {"x": [panel["y"]]}
    if kind in ("line", "scatter"):
        return {"x": [panel["x"]], "y": [panel[k] for k in ("y", "low", "high") if k in panel]}
    return {"y": [panel["y"]]}


def audit_rows(panel, indexed, publication):
    fields = numeric_fields(panel)
    ranges, excluded = {}, {}
    for dimension, columns in fields.items():
        limits = panel.get(dimension + "lim")
        if dimension == "color":
            limits = [panel.get("vmin"), panel.get("vmax")]
        finite = [(row_id, [checked(row[c], c) for c in columns]) for row_id, row in indexed]
        ranges[dimension] = [min(min(values) for _,values in finite), max(max(values) for _,values in finite)]
        if limits:
            affected = [i for i, values in finite if any(
                (limits[0] is not None and v < limits[0]) or (limits[1] is not None and v > limits[1])
                for v in values)]
            if affected:
                excluded[dimension] = affected
    if panel["kind"] == "histogram" and isinstance(panel.get("bins"), list):
        edges = [checked(x, "histogram bin edge") for x in panel["bins"]]
        if len(edges) < 2 or any(a >= b for a,b in zip(edges, edges[1:])):
            raise ValueError("Histogram edges must be strictly increasing.")
        outside = [i for i,row in indexed if not edges[0] <= checked(row[panel["y"]], panel["y"]) <= edges[-1]]
        if outside:
            excluded["histogram_bins"] = outside
    if publication and excluded and not str(panel.get("clipping_reason", "")).strip():
        counts = ", ".join(f"{axis}={len(rows)}" for axis, rows in excluded.items())
        raise ValueError(f"Plot limits hide or saturate source rows ({counts}). Give clipping_reason or expand the display.")
    columns = list(dict.fromkeys([c for group in fields.values() for c in group] +
                                [panel[k] for k in ("label","group","id") if k in panel] +
                                list(panel.get("where", {}))))
    return {"input_ranges": ranges, "outside_display": excluded}, columns


def validate_uncertainty(panel, publication):
    displays_interval = panel["kind"] == "interval" or (
        panel["kind"] == "line" and ("low" in panel or "high" in panel))
    if not displays_interval:
        return
    meta = panel.get("uncertainty")
    if meta is None and not publication:
        return
    kinds = {"confidence", "credible", "prediction", "percentile", "sd", "se", "other"}
    if not isinstance(meta, dict) or meta.get("kind") not in kinds or not str(meta.get("method", "")).strip():
        raise ValueError("Declare uncertainty.kind and uncertainty.method for error bars or bands.")
    if meta["kind"] in {"confidence","credible","prediction"}:
        level = meta.get("level")
        if type(level) not in (int,float) or not 0 < level < 1:
            raise ValueError("Declare an uncertainty.level between 0 and 1 for this interval.")


def check_shared_scales(panels):
    scales = {}
    axis_groups = (("x_group", "xlim", "x_unit"), ("y_group", "ylim", "y_unit"),
                   ("color_group", "color", "color_unit"))
    allowed = {
        "x_group": {"line","scatter","histogram","interval","ecdf"},
        "y_group": {"line","scatter","histogram","box","violin","bar","paired","ecdf"},
        "color_group": {"heatmap","image"},
    }
    for index, panel in enumerate(panels, 1):
        for key, limits, unit in axis_groups:
            if key not in panel:
                continue
            if panel["kind"] not in allowed[key] or not str(panel.get(unit,"")).strip():
                raise ValueError(f"Panel {index}: {key} requires a compatible panel and declared {unit}.")
            values = ((panel.get("vmin"),panel.get("vmax")) if key == "color_group"
                      else panel.get(limits, []))
            if len(values) != 2 or None in values:
                raise ValueError(f"Panel {index}: shared scale {panel[key]} requires fixed limits.")
            lower, upper = [checked(x, key) for x in values]
            if lower >= upper:
                raise ValueError(f"Panel {index}: shared scale limits must increase.")
            appearance = (color_style(panel),) if key == "color_group" else ()
            signature = (lower, upper, panel[unit], *appearance)
            group = (key, panel[key])
            if group in scales and scales[group] != signature:
                raise ValueError(f"Inconsistent scale {panel[key]}: units, limits and color mapping must agree.")
            scales[group] = signature


def color_style(panel):
    center = panel.get("color_center")
    default = "RdBu_r" if center is not None else ("gray" if panel["kind"] == "image" else "cividis")
    return panel.get("cmap", default), center


def check_palette(panel, publication):
    if panel["kind"] not in ("heatmap", "image"):
        return
    cmap, center = color_style(panel)
    rainbow = {"jet","rainbow","gist_rainbow","turbo","nipy_spectral","hsv"}
    if publication and cmap.lower().removesuffix("_r") in rainbow and not panel.get("palette_reason"):
        raise ValueError("Choose a perceptual palette or document palette_reason for this special case.")
    if center is not None:
        lo, hi = panel.get("vmin"),panel.get("vmax")
        if lo is None or hi is None or not checked(lo,"vmin") < checked(center,"color_center") < checked(hi,"vmax"):
            raise ValueError("color_center requires vmin < color_center < vmax.")


def write_panel_data(directory, letter, indexed, columns):
    name = f"panel-{letter}-data.csv"
    with (directory / name).open("w",encoding="utf-8",newline="") as handle:
        writer = csv.writer(handle,lineterminator="\n")
        writer.writerow(["_source_record", *columns])
        writer.writerows([index, *[row[c] for c in columns]] for index,row in indexed)
    return name


def verify(recipe, out):
    recipe, out = recipe.resolve(), out.resolve()
    manifest = json.loads((out / "figure-manifest.json").read_bytes())
    if manifest["recipe_sha256"] != digest(recipe):
        raise ValueError("The original recipe has changed.")
    for name, expected in manifest["files"].items():
        if digest(source_file(out,name)) != expected:
            raise ValueError(f"Changed exported figure artifact: {name}")
    for panel in manifest["panels"]:
        if "source" in panel and digest(source_file(recipe.parent,panel["source"])) != panel["sha256"]:
            raise ValueError(f"Changed panel source: {panel['source']}")
    return len(manifest["panels"])
