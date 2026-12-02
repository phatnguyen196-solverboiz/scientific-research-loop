"""Build the denoising study paper and a machine-readable claim map from a run ledger."""
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "skills/scientific-research-loop/scripts"))
sys.path.insert(0, str(ROOT / "evaluation"))
from challenge import challenge
from researchloop.evidence import resolve
from researchloop.ledger import Ledger, StudyError, digest, gates, read
from researchloop.manuscript import export
from researchloop.reporting import write_audit


def benchmark_evidence(ledger, destination):
    report = challenge(ledger)
    path = destination / "fault-diagnostics.json"
    path.write_text(json.dumps(report, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8")
    metrics = {
        "valid_total": ("valid",),
        "invalid_total": ("invalid",),
        "lookup_accepted": ("counts", "numeric_only", "valid_accepted"),
        "lookup_rejected": ("counts", "numeric_only", "invalid_rejected"),
        "bound_accepted": ("counts", "context_bound", "valid_accepted"),
        "bound_rejected": ("counts", "context_bound", "invalid_rejected"),
    }
    fingerprint = digest(path)
    extra = {}
    for name, keys in metrics.items():
        value = report
        for key in keys:
            value = value[key]
        extra[name] = {
            "run_id": "confirm-001",
            "source_kind": "fault_challenge",
            "artifact": path.name,
            "sha256": fingerprint,
            "json_pointer": "/" + "/".join(keys),
            "generator": "evaluation/challenge.py",
            "generator_sha256": digest(ROOT / "evaluation/challenge.py"),
            "confirmation_receipt_sha256": report["reference_receipt_sha256"],
            "unit": "records",
            "value": value,
            "digits": 0,
        }
    return extra


def matches_reference_design(ledger):
    """The worked narrative describes one particular algorithm and development sequence."""
    reference = ROOT / "studies/denoising"
    known_protocol = read(reference / "protocol.json")
    if ledger.check_protocol() != known_protocol:
        return False
    if ledger.check_selection()["run_id"] != "dev-002":
        return False
    if read(ledger.runs / "dev-001/receipt.json")["status"] != "ok":
        return False
    first, _ = ledger.verify_run("dev-001")
    selected, _ = ledger.verified_confirmation()
    return (first["candidate_sha256"] == digest(reference / "methods/median5.json")
            and selected["candidate_sha256"] == digest(reference / "methods/screen-mean5.json"))


def measured_summary(ledger, outcome, crosswalk=None):
    """Produce an appropriately narrower report for alternative or negative runs."""
    plan = ledger.check_protocol()
    blocks = []
    extra = {}

    def heading(text):
        blocks.append({"kind": "heading", "text": text})

    def paragraph(text):
        blocks.append({"kind": "p", "text": text})

    heading("Question and design")
    paragraph(plan["question"])
    paragraph(plan["baseline"] + " " + plan["selection_rule"])
    heading("Outcome")
    if ledger.final.exists():
        _, data = ledger.verified_confirmation()
        assessed = gates(plan, data)
        rows = []
        for i, item in enumerate(assessed):
            name = "endpoint_" + str(i)
            spec = dict(plan["gates"][i],run_id="confirm-001",split="confirm")
            extra[name] = {
                **resolve(ledger,spec), "source_kind": "registered_gate", "digits": 5,
            }
            rows.append([item["id"], "[[" + name + "]]", item["operator"] + " " + str(item["threshold"]),
                         "Passed" if item["passed"] else "Missed"])
        paragraph("The reserved confirmation split was evaluated once. The joint registered outcome was " + outcome + ".")
        blocks.append({"kind": "table", "caption": "Registered confirmation endpoints",
                       "columns": ["Endpoint", "Observed bound", "Criterion", "Verdict"], "rows": rows})
        secondary = plan.get("reporting_endpoints", []) + (crosswalk["endpoints"] if crosswalk else [])
        if secondary:
            heading("Additional planned endpoints")
            for i, item in enumerate(secondary):
                name = f"secondary_outcome_{i}"
                spec = dict(item,run_id="confirm-001",split="confirm")
                extra[name] = {**resolve(ledger,spec), "digits":5}
                paragraph(f"{item['id']} ({item['unit']}) had a value of [[{name}]].")
    elif (ledger.runs / "confirm-001").exists():
        paragraph("A technical failure occurred after the confirmation slot was reserved. Its receipt records the failure. The available numerical evidence concerns development only.")
    else:
        paragraph("Development stopped before a candidate qualified for a confirmation run. The available results concern development only.")
    heading("Interpretation")
    paragraph("The verdict is confined to the declared evaluation criteria and sampled units. Inspect the development ledger for unsuccessful attempts and technical failures. A further confirmatory claim requires independently reserved evidence.")
    heading("Data and provenance")
    paragraph("The protocol, method, run receipts and source observations accompany the machine-readable ledger. This artifact was prepared with AI assistance. Human authors retain responsibility for scientific interpretation and any submission decision.")
    return {"title": "Evaluation of the registered denoising workflow",
            "byline": "Computational study record", "outcome": outcome, "blocks": blocks}, extra


def build(study, run, destination, pdf):
    ledger = Ledger(study, run)
    decision = read(ledger.out / "decision.json")
    ledger.verify()
    outcome = decision["outcome"]
    destination = destination.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="paper-build-", dir=destination.parent) as tmp:
        staging = Path(tmp)
        crosswalk = read(HERE / "outcome-crosswalk.json")
        if read(ledger.lock)["files"]["protocol.json"] != crosswalk["protocol_sha256"]:
            crosswalk = None
        if outcome == "supported" and ledger.final.exists() and matches_reference_design(ledger):
            article = read(HERE / "article.template.json")
            article["references"] = read(ledger.study / "bibliography.json")
            extra = benchmark_evidence(ledger, staging)
        else:
            article, extra = measured_summary(ledger, outcome, crosswalk)
        export(article, ledger, staging, pdf=pdf, extra=extra)
        coverage = write_audit(ledger, staging / "claim-map.json", staging / "outcome-audit.json", crosswalk)
        if not coverage["complete"]:
            raise StudyError("Manuscript left unresolved registered outcomes: " + ", ".join(coverage["missing"]))
        old_tex = destination / "manuscript.tex"
        if not pdf and (destination / "manuscript.pdf").is_file() and (
                not old_tex.is_file() or digest(old_tex) != digest(staging / old_tex.name)):
            raise StudyError("Existing PDF has different source. Choose a new destination or rebuild with --pdf.")
        for name in ("effect-intervals.svg", "fault-diagnostics.json"):
            stale = destination / name
            if stale.exists() and not (staging / name).exists():
                raise StudyError("This destination has artifacts from a different design. Choose a fresh destination.")
        for item in staging.iterdir():
            shutil.copy2(item, destination / item.name)
    return outcome


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, default=ROOT / "studies/denoising")
    parser.add_argument("--run", type=Path, default=ROOT / "evidence/reference")
    parser.add_argument("--destination", type=Path, default=HERE)
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    print("Manuscript outcome:", build(args.study, args.run, args.destination, args.pdf))
