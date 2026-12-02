"""Reference experiment. Standard library only. Read the protocol before changing this file."""
import argparse
import csv
import hashlib
import json
import math
import random
import statistics as st
from pathlib import Path


def smooth(values, width, reducer):
    radius = width // 2
    padded = [values[0]] * radius + values + [values[-1]] * radius
    return [reducer(padded[i:i + width]) for i in range(len(values))]


def filter_candidate(y, method):
    kind, width = method["kind"], method["window"]
    if width not in (3, 5):
        raise ValueError("Supported window sizes are three and five.")
    if kind == "median":
        out = smooth(y, width, st.median)
        return out, out
    if kind == "mean":
        return smooth(y, width, st.fmean), y
    if kind == "screen_then_mean":
        cutoff = method["cutoff"]
        if not 0 < cutoff < 10:
            raise ValueError("Invalid cutoff.")
        local_med = smooth(y, 3, st.median)
        screened = [m if abs(v - m) > cutoff else v for v, m in zip(y, local_med)]
        return smooth(screened, width, st.fmean), screened
    raise ValueError(f"Unknown filter: {kind}")


def reference_signal(seed, length):
    rng = random.Random(seed)
    phase, offset = (rng.uniform(0, 2 * math.pi) for _ in range(2))
    period1, period2 = rng.uniform(34, 60), rng.uniform(13, 23)
    return [0.85 * math.sin(2 * math.pi * i / period1 + phase)
            + 0.25 * math.sin(2 * math.pi * i / period2 + offset) for i in range(length)]


def contaminate(truth, seed, condition, sim):
    rng = random.Random(seed * 13 + 97)
    noisy = [v + rng.gauss(0, sim["sigma"]) for v in truth]
    if condition == "gaussian":
        return noisy
    for i in range(len(noisy)):
        if rng.random() < sim["impulse_probability"]:
            effect = rng.choice((-1, 1)) * rng.uniform(*sim["amplitude_range"])
            noisy[i] += effect
            if condition == "burst" and i + 1 < len(noisy):
                noisy[i + 1] += effect
    return noisy


def historical_reference(base):
    with (base / "data/sunspots.csv").open(encoding="utf-8",newline="") as f:
        rows = list(csv.DictReader(f))
    years = [int(row["YEAR"]) for row in rows]
    if years != list(range(1700, 2009)):
        raise ValueError("Incomplete historical reference.")
    y = [float(row["SUNACTIVITY"]) for row in rows]
    mu, scale = st.fmean(y), st.pstdev(y)
    return [(v - mu) / scale for v in y]


def loss(truth, prediction, trim):
    return st.fmean(abs(a-b) for a,b in zip(truth[trim:-trim], prediction[trim:-trim]))


def quantile(ordered, p):
    index = (len(ordered) - 1) * p
    lo = math.floor(index)
    return ordered[lo] + (ordered[math.ceil(index)] - ordered[lo]) * (index-lo)


def paired_interval(differences, draws, rng_seed):
    rng = random.Random(rng_seed)
    n = len(differences)
    values = sorted(st.fmean(rng.choices(differences, k=n)) for _ in range(draws))
    return quantile(values, 0.025), quantile(values, 0.975)


def evaluate(protocol, method, base, split):
    sim = protocol["simulation"]
    plan = protocol["split_design"]
    seeds = {k: set(range(v["first_seed"], v["first_seed"] + v["count"])) for k,v in plan.items()}
    if seeds["dev"] & seeds["confirm"]:
        raise ValueError("Overlapping independent-unit IDs.")
    conditions = ["gaussian", "impulse"]
    historic = None
    if split == "confirm":
        conditions += ["burst", "sunspots"]
        historic = historical_reference(base)
    rows, observations = [], []
    for idx, condition in enumerate(conditions):
        current = []
        for seed in sorted(seeds[split]):
            truth = historic if condition == "sunspots" else reference_signal(seed, sim["length"])
            y = contaminate(truth, seed, condition, sim)
            baseline = smooth(y, 5, st.fmean)
            prediction, ablation = filter_candidate(y, method)
            ref, cand, part = [loss(truth, x, sim["trim"]) for x in (baseline,prediction,ablation)]
            current.append({"condition":condition,"seed":seed,"baseline_mae":ref,
                            "candidate_mae":cand,"gain":ref-cand,"without_final_mean_mae":part})
        rows.extend(current)
        diffs = [r["gain"] for r in current]
        low, high = paired_interval(diffs, sim["bootstrap_draws"], 51137 + idx)
        unit = "reference_sd" if condition == "sunspots" else "amplitude"
        for metric, stat, value in [
            ("baseline_mae","mean",st.fmean(r["baseline_mae"] for r in current)),
            ("candidate_mae","mean",st.fmean(r["candidate_mae"] for r in current)),
            ("mae_gain","mean",st.fmean(diffs)), ("mae_gain","lo95",low), ("mae_gain","hi95",high),
            ("without_final_mean_mae","mean",st.fmean(r["without_final_mean_mae"] for r in current)),
        ]:
            observations.append({"condition":condition,"metric":metric,"stat":stat,"unit":unit,"value":value})
    return rows, observations


def main():
    parser = argparse.ArgumentParser()
    for name in ("protocol","method","output"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--split",choices=["dev","confirm"],required=True)
    parser.add_argument("--run-id",required=True)
    args = parser.parse_args()
    protocol = json.loads(args.protocol.read_text(encoding="utf-8"))
    method = json.loads(args.method.read_bytes())
    rows, observed = evaluate(protocol, method, args.protocol.parent, args.split)
    with (args.output/"per_series.csv").open("x",encoding="utf-8",newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    artifact = {"run_id":args.run_id,"split":args.split,"method":method["id"],
                "candidate_sha256":hashlib.sha256(args.method.read_bytes()).hexdigest(),
                "observations":observed}
    (args.output/"results.json").write_text(json.dumps(artifact,indent=2,allow_nan=False)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
