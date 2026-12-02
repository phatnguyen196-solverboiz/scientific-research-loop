"""Populate the portable figure examples from the verified denoising study."""
import argparse
import csv
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/scientific-research-loop"
sys.path.insert(0, str(SKILL / "scripts"))
from researchloop.ledger import Ledger, digest

IMPULSE = "Sparse impulses"
GAUSSIAN = "Gaussian only"
BURST = "Adjacent bursts"
CONDITIONS = {"impulse": IMPULSE, "gaussian": GAUSSIAN, "burst": BURST}


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=SKILL / "assets/figure-example")
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    study = ROOT / "studies/denoising"
    run = ROOT / "evidence/reference"
    ledger = Ledger(study,run)
    ledger.verify()
    receipt, result = ledger.verified_confirmation()
    confirm = run/"runs/confirm-001"
    with (confirm/"per_series.csv").open(encoding="utf-8",newline="") as handle:
        source = list(csv.DictReader(handle))
    rows = [dict(row,condition=CONDITIONS[row["condition"]]) for row in source if row["condition"] in CONDITIONS]
    write_csv(out/"paired-data.csv", rows)
    write_csv(out/"ecdf-data.csv", [
        {"condition":row["condition"], "method":label, "mae":row[key]}
        for row in rows if row["condition"] in (GAUSSIAN,IMPULSE)
        for label,key in (("Baseline","baseline_mae"),("Selected","candidate_mae"))])
    values = {(row["condition"],row["metric"],row["stat"]):row["value"] for row in result["observations"]}
    write_csv(out/"estimates.csv", [
        {"condition":CONDITIONS[code], "gain":values[code,"mae_gain","mean"],
         "lo95":values[code,"mae_gain","lo95"], "hi95":values[code,"mae_gain","hi95"],
         "baseline":values[code,"baseline_mae","mean"], "selected":values[code,"candidate_mae","mean"],
         "screen":values[code,"without_final_mean_mae","mean"]}
        for code in ("impulse","gaussian","burst")])
    shutil.copyfile(study/"data/sunspots.csv", out/"reference-sunspots.csv")
    # A deterministic raster fixture with known geometry, used to demonstrate layout only.
    image = [[int(235*max(0, 1-((x-43)**2+(y-37)**2)/1000))
              if (x//6 + y//6)%2==0 else 26 for x in range(96)] for y in range(74)]
    with (out/"simulated-raster.pgm").open("wb") as handle:
        handle.write(b"P5\n96 74\n255\n" + bytes(value for row in image for value in row))
    originals = (confirm/"results.json", confirm/"per_series.csv", study/"data/sunspots.csv")
    metadata = {"confirmation_id":receipt["run_id"],"candidate_sha256":receipt["candidate_sha256"],
                "sources":{p.relative_to(ROOT).as_posix():digest(p) for p in originals},
                "derivation":"Only the three synthetic signal conditions are displayed in the paired experiment. Display labels replace condition IDs. Estimates and interval endpoints are copied at full precision. The PGM is generated here and conveys no observations."}
    (out/"data-provenance.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
